from django.db import transaction
from django.utils import timezone

from orders.models import Order
from catalog.models import Product
from .models import Payment


class PaymentService:

    @staticmethod
    @transaction.atomic
    def complete_payment(payment, reference_id):

        payment = (
            Payment.objects
            .select_for_update()
            .select_related("order")
            .get(id=payment.id)
        )

        if payment.status == "success":
            return payment

        if payment.status != "pending":
            raise ValueError("این پرداخت قابل تکمیل نیست.")

        order = (
            Order.objects
            .select_for_update()
            .get(id=payment.order_id)
        )

        if order.status != "pending":
            raise ValueError("این سفارش قابل پرداخت نیست.")

        if order.expires_at and order.expires_at <= timezone.now():
            raise ValueError("مهلت پرداخت این سفارش به پایان رسیده است.")

        if payment.amount != order.total_price:
            raise ValueError("مبلغ پرداخت با مبلغ سفارش مطابقت ندارد.")

        payment.status = "success"
        payment.reference_id = reference_id
        payment.paid_at = timezone.now()

        payment.save(
            update_fields=[
                "status",
                "reference_id",
                "paid_at",
                "updated_at",
            ]
        )

        order.status = "paid"

        order.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return payment

    @staticmethod
    @transaction.atomic
    def refund_wallet_payment(payment):

        from wallet.models import Wallet, WalletTransaction

        # -----------------------------
        # Lock payment
        # -----------------------------

        payment = (
            Payment.objects
            .select_for_update()
            .select_related("order", "user")
            .get(id=payment.id)
        )

        if payment.status != "success":
            raise ValueError(
                "فقط پرداخت‌های موفق قابل استرداد هستند."
            )

        # -----------------------------
        # Lock order
        # -----------------------------

        order = (
            Order.objects
            .select_for_update()
            .get(id=payment.order_id)
        )

        if order.status not in ["paid", "processing"]:
            raise ValueError(
                "این سفارش قابل استرداد نیست."
            )

        # -----------------------------
        # Only wallet payments
        # -----------------------------

        if payment.gateway != "wallet":
            raise ValueError(
                "این پرداخت از طریق کیف پول انجام نشده است."
            )

        # -----------------------------
        # Lock wallet
        # -----------------------------

        wallet = (
            Wallet.objects
            .select_for_update()
            .filter(user=payment.user)
            .first()
        )

        if not wallet:
            raise ValueError(
                "کیف پول کاربر پیدا نشد."
            )

        # -----------------------------
        # Prevent duplicate refund
        # -----------------------------

        existing_refund = (
            WalletTransaction.objects
            .filter(
                wallet=wallet,
                order=order,
                source="refund",
                status="success",
            )
            .first()
        )

        if existing_refund:
            raise ValueError(
                "این سفارش قبلاً مسترد شده است."
            )

        # -----------------------------
        # Restore wallet balance
        # -----------------------------

        old_balance = wallet.balance
        new_balance = old_balance + payment.amount

        wallet.balance = new_balance

        wallet.save(
            update_fields=[
                "balance",
                "updated_at",
            ]
        )

        # -----------------------------
        # Create refund transaction
        # -----------------------------

        refund_transaction = WalletTransaction.objects.create(
            wallet=wallet,
            order=order,
            transaction_type="credit",
            source="refund",
            status="success",
            amount=payment.amount,
            balance_after=new_balance,
            description=f"بازگشت وجه سفارش #{order.id}",
        )

        # -----------------------------
        # Restore product stock
        # -----------------------------

        order_items = order.items.all()

        for item in order_items:

            product = (
                Product.objects
                .select_for_update()
                .get(id=item.product_id)
            )

            product.stock += item.quantity

            product.save(
                update_fields=[
                    "stock",
                    "updated_at",
                ]
            )

        # -----------------------------
        # Update payment
        # -----------------------------

        payment.status = "refunded"

        payment.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        # -----------------------------
        # Update order
        # -----------------------------

        order.status = "refunded"

        order.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return {
            "payment": payment,
            "order": order,
            "wallet": wallet,
            "transaction": refund_transaction,
        }