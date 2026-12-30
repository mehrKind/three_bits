
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

from django.db import transaction
from django.db.models import F
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from addresses.models import Address
from cart.models import Cart
from catalog.models import Product

from .models import Order, OrderItem
from .serializers import OrderSerializer, CreateOrderSerializer
from .services import OrderService
from cart.serializers import cart_signature
from rest_framework.exceptions import ValidationError, APIException
from django.shortcuts import get_object_or_404
from wallet.models import Wallet, WalletTransaction
from wallet.serializers import WalletSerializer, WalletTransactionSerializer

from payments.services import PaymentService
from payments.models import Payment

from wallet.serializers import WalletSerializer
from payments.serializers import PaymentSerializer


class CartChanged(APIException):
    status_code = 409
    default_detail = "سبد خرید یا قیمت کالاها تغییر کرده است. سبد را بررسی و دوباره تأیید کنید."


class OrderListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        OrderService.expire_user_orders(request.user)
        orders = Order.objects.filter(user=request.user).prefetch_related("items").order_by("-created_at")
        return Response({"status": True, "data": OrderSerializer(orders, many=True).data})

    @transaction.atomic
    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        request_id = data.get("request_id")
        OrderService.expire_user_orders(request.user)
        cart = Cart.objects.select_for_update().filter(user=request.user).first()
        # A retry after a timeout returns the original order, including after the cart was emptied.
        if request_id:
            existing = Order.objects.filter(user=request.user, request_id=request_id).first()
            if existing:
                if existing.address_id != data["address_id"]:
                    raise CartChanged("شناسه درخواست قبلاً برای آدرس دیگری استفاده شده است.")
                return Response({"status": True, "data": OrderSerializer(existing).data})
        address = get_object_or_404(Address, pk=data["address_id"], user=request.user)
        if not cart:
            raise ValidationError({"message": "سبد خرید خالی است."})
        items = list(cart.items.select_related("product").order_by("product_id"))
        if not items:
            raise ValidationError({"message": "سبد خرید خالی است."})
        products = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=[i.product_id for i in items]).order_by("pk")}
        subtotal = Decimal("0")
        for item in items:
            product = products[item.product_id]
            item.product = product
            if not product.is_active or item.quantity <= 0 or product.stock < item.quantity or product.price < 0:
                raise ValidationError({"message": f"محصول «{product.name}» غیرفعال است یا موجودی/قیمت معتبر ندارد."})
            subtotal += product.price * item.quantity
        if data.get("cart_signature") and data["cart_signature"] != cart_signature(items):
            raise CartChanged()
        if subtotal > Decimal("999999999999.99"):
            raise ValidationError({"message": "مبلغ سفارش از سقف مجاز بیشتر است."})
        order = Order.objects.create(
            user=request.user, address=address, request_id=request_id, status="pending",
            receiver_name=address.receiver_name, receiver_phone=address.phone,
            province=address.province, city=address.city, address_text=address.address,
            postal_code=address.postal_code, subtotal=subtotal, discount=0,
            shipping_cost=0, total_price=subtotal,
            expires_at=timezone.now() + timedelta(minutes=15),
        )
        for item in items:
            product = products[item.product_id]
            OrderItem.objects.create(order=order, product=product, product_name=product.name,
                product_model=product.model or "", price=product.price,
                quantity=item.quantity, total_price=product.price * item.quantity)
            # Conditional update also protects stock on databases without row-level locks.
            changed = Product.objects.filter(pk=product.pk, stock__gte=item.quantity).update(stock=F("stock") - item.quantity)
            if not changed:
                raise ValidationError({"message": "موجودی تغییر کرده است؛ دوباره تلاش کنید."})
        cart.items.all().delete()
        return Response({"status": True, "message": "سفارش ثبت شد.", "data": OrderSerializer(order).data}, status=201)


class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    # =========================================
    # دریافت جزئیات یک سفارش
    # GET /api/v1/orders/<id>/
    # =========================================
    def get(self, request, pk):
        OrderService.expire_user_orders(request.user)
        order = (
            Order.objects
            .filter(id=pk, user=request.user)
            .prefetch_related("items")
            .first()
        )

        if not order:
            return Response(
                {
                    "status": False,
                    "message": "سفارش پیدا نشد.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = OrderSerializer(order)

        return Response(
            {
                "status": True,
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class OrderCancelView(APIView):
    permission_classes = [IsAuthenticated]

    # =========================================
    # لغو سفارش در انتظار پرداخت
    # PATCH /api/v1/orders/<id>/cancel/
    # =========================================
    @transaction.atomic
    def patch(self, request, pk):
        # قفل سفارش برای جلوگیری از لغو هم‌زمان و
        # برگرداندن دوباره موجودی
        order = (
            Order.objects
            .select_for_update()
            .filter(id=pk, user=request.user)
            .first()
        )

        if not order:
            return Response(
                {
                    "status": False,
                    "message": "سفارش پیدا نشد.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if order.status != "pending":
            return Response(
                {
                    "status": False,
                    "message": (
                        "فقط سفارش‌های در انتظار پرداخت "
                        "قابل لغو هستند."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.payments.filter(status="pending").update(status="cancelled")

        # دریافت اقلام سفارش به ترتیب ثابت
        items = list(
            OrderItem.objects
            .filter(order=order)
            .order_by("product_id")
        )

        # برگرداندن موجودی محصولات
        for item in items:
            Product.objects.filter(id=item.product_id).update(
                stock=F("stock") + item.quantity
            )

        # تغییر وضعیت سفارش
        order.status = "cancelled"
        order.save(update_fields=["status", "updated_at"])

        order = (
            Order.objects
            .prefetch_related("items")
            .get(id=order.id)
        )

        serializer = OrderSerializer(order)

        return Response(
            {
                "status": True,
                "message": "سفارش با موفقیت لغو شد.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )
        

# pay with wallet
class OrderPayWithWalletView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):

        # =========================
        # Lock Order
        # =========================
        order = (
            Order.objects
            .select_for_update()
            .filter(
                id=pk,
                user=request.user
            )
            .prefetch_related("items")
            .first()
        )

        if not order:
            return Response(
                {
                    "status": False,
                    "message": "سفارش پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # =========================
        # فقط سفارش pending
        # =========================
        if order.status != "pending":
            return Response(
                {
                    "status": False,
                    "message": "این سفارش قابل پرداخت نیست."
                },
                status=status.HTTP_400_BAD_REQUEST
            )
            
        # بررسی پایان مهلت پرداخت
        if order.expires_at and order.expires_at <= timezone.now():
            OrderService.expire_order(order.id)
            return Response(
                {
                    "status": False,
                    "message": "مهلت پرداخت این سفارش به پایان رسیده است.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =========================
        # Lock Wallet
        # =========================
        wallet = (
            Wallet.objects
            .select_for_update()
            .filter(user=request.user)
            .first()
        )

        if not wallet:
            return Response(
                {
                    "status": False,
                    "message": "کیف پول شما پیدا نشد."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # =========================
        # بررسی موجودی
        # =========================
        if wallet.balance < order.total_price:
            return Response(
                {
                    "status": False,
                    "message": "موجودی کیف پول برای پرداخت این سفارش کافی نیست.",
                    "data": {
                        "wallet_balance": wallet.balance,
                        "order_total": order.total_price,
                        "required": order.total_price - wallet.balance,
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # =========================
        # محاسبه موجودی جدید
        # =========================
        old_balance = wallet.balance
        new_balance = old_balance - order.total_price

        # =========================
        # کم کردن موجودی کیف پول
        # =========================
        wallet.balance = new_balance
        wallet.save(
            update_fields=[
                "balance",
                "updated_at"
            ]
        )

        # =========================
        # ثبت تراکنش کیف پول
        # =========================
        wallet_transaction = WalletTransaction.objects.create(
            wallet=wallet,
            order=order,
            transaction_type="debit",
            source="order",
            status="success",
            amount=order.total_price,
            balance_after=new_balance,
            description=f"پرداخت سفارش #{order.id}",
        )
        payment = Payment.objects.create(
            order=order,
            user=request.user,
            amount=order.total_price,
            gateway="wallet",
            status="success",
            reference_id=f"WALLET-{wallet_transaction.id}",
            paid_at=timezone.now(),
            description=f"پرداخت سفارش #{order.id} از کیف پول",
        )

        # =========================
        # تغییر وضعیت سفارش
        # =========================
        order.payments.filter(status="pending").update(status="cancelled")
        order.status = "paid"
        order.save(
            update_fields=[
                "status",
                "updated_at"
            ]
        )

        # =========================
        # خروجی
        # =========================
        return Response(
            {
                "status": True,
                "message": "سفارش با موفقیت از کیف پول پرداخت شد.",
                "data": {
                    "order": OrderSerializer(order).data,

                    "wallet": WalletSerializer(wallet).data,

                    "transaction": WalletTransactionSerializer(
                        wallet_transaction
                    ).data,

                    "payment": PaymentSerializer(
                        payment
                    ).data,
                }
            },
            status=status.HTTP_200_OK
        )
        
        
class OrderRefundView(APIView):
    
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):

        order = (
            Order.objects
            .select_for_update()
            .filter(
                id=pk,
                user=request.user,
            )
            .first()
        )

        if not order:
            return Response(
                {
                    "status": False,
                    "message": "سفارش پیدا نشد.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if order.status not in ["paid", "processing"]:
            return Response(
                {
                    "status": False,
                    "message": "این سفارش قابل استرداد نیست.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =========================
        # پیدا کردن Payment
        # =========================

        payment = (
            Payment.objects
            .filter(
                order=order,
                status="success",
            )
            .order_by("-created_at")
            .first()
        )

        if not payment:
            return Response(
                {
                    "status": False,
                    "message": "پرداخت موفقی برای این سفارش پیدا نشد.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =========================
        # فعلاً فقط Wallet
        # =========================

        if payment.gateway == "wallet":

            try:

                result = PaymentService.refund_wallet_payment(
                    payment
                )

            except ValueError as e:

                return Response(
                    {
                        "status": False,
                        "message": str(e),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            return Response(
                {
                    "status": True,
                    "message": "مبلغ سفارش با موفقیت مسترد شد.",
                    "data": {
                        "order": OrderSerializer(
                            result["order"]
                        ).data,

                        "payment": PaymentSerializer(
                            result["payment"]
                        ).data,

                        "wallet": WalletSerializer(
                            result["wallet"]
                        ).data,
                    },
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            {
                "status": False,
                "message": "استرداد این نوع پرداخت فعلاً فعال نیست.",
            },
            status=status.HTTP_400_BAD_REQUEST,
        )