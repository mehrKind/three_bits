from django.db import transaction
from orders.services import OrderService

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order

from .gateways.mock import MockGateway
from .models import Payment
from .serializers import PaymentSerializer
from .services import PaymentService


class PaymentCreateView(APIView):

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, order_id):
        OrderService.expire_user_orders(request.user)

        order = (
            Order.objects
            .select_for_update()
            .filter(
                id=order_id,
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

        # فقط سفارش pending قابل پرداخت است
        if order.status != "pending":
            return Response(
                {
                    "status": False,
                    "message": "این سفارش قابل پرداخت نیست.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # اگر قبلاً یک پرداخت pending داریم
        existing_payment = (
            Payment.objects
            .filter(
                order=order,
                status="pending",
            )
            .order_by("-created_at")
            .first()
        )

        if existing_payment:

            return Response(
                {
                    "status": True,
                    "message": "برای این سفارش قبلاً درخواست پرداخت ایجاد شده است.",
                    "data": {
                        "payment": PaymentSerializer(
                            existing_payment
                        ).data,
                        "payment_url": (
                            f"/api/v1/payments/mock/pay/"
                            f"{existing_payment.authority}/"
                        ),
                    },
                },
                status=status.HTTP_200_OK,
            )

        # ایجاد Payment
        payment = Payment.objects.create(
            order=order,
            user=request.user,
            amount=order.total_price,
            gateway="mock",
            status="pending",
            description=f"پرداخت سفارش #{order.id}",
        )

        # درخواست به Mock Gateway
        gateway_result = MockGateway.create_payment(payment)

        if not gateway_result["success"]:

            payment.status = "failed"

            payment.save(
                update_fields=[
                    "status",
                    "updated_at",
                ]
            )

            return Response(
                {
                    "status": False,
                    "message": "ایجاد پرداخت ناموفق بود.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment.refresh_from_db()

        return Response(
            {
                "status": True,
                "message": "درخواست پرداخت با موفقیت ایجاد شد.",
                "data": {
                    "payment": PaymentSerializer(
                        payment
                    ).data,
                    "payment_url": gateway_result["payment_url"],
                },
            },
            status=status.HTTP_201_CREATED,
        )
        


class MockPaymentView(APIView):
    
    permission_classes = [IsAuthenticated]

    def get(self, request, authority):
        OrderService.expire_user_orders(request.user)

        payment = (
            Payment.objects
            .select_related("order")
            .filter(
                authority=authority,
                user=request.user,
            )
            .first()
        )

        if not payment:
            return Response(
                {
                    "status": False,
                    "message": "پرداخت پیدا نشد.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if payment.status != "pending":
            return Response(
                {
                    "status": False,
                    "message": "این پرداخت دیگر قابل انجام نیست.",
                    "data": PaymentSerializer(payment).data,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "status": True,
                "message": "صفحه پرداخت تستی",
                "data": {
                    "payment_id": payment.id,
                    "order_id": payment.order_id,
                    "amount": payment.amount,
                    "authority": payment.authority,
                    "gateway": payment.gateway,
                    "actions": {
                        "success": (
                            f"/api/v1/payments/mock/"
                            f"{payment.authority}/success/"
                        ),
                        "failed": (
                            f"/api/v1/payments/mock/"
                            f"{payment.authority}/failed/"
                        ),
                    },
                },
            },
            status=status.HTTP_200_OK,
        )
        
        
        
class MockPaymentSuccessView(APIView):
    
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, authority):
        OrderService.expire_user_orders(request.user)

        payment = (
            Payment.objects
            .select_for_update()
            .select_related("order")
            .filter(
                authority=authority,
                user=request.user,
            )
            .first()
        )

        if not payment:
            return Response(
                {
                    "status": False,
                    "message": "پرداخت پیدا نشد.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if payment.status != "pending":

            return Response(
                {
                    "status": False,
                    "message": "این پرداخت قبلاً تعیین تکلیف شده است.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        order = (
            Order.objects
            .select_for_update()
            .get(id=payment.order_id)
        )

        if order.status != "pending":

            return Response(
                {
                    "status": False,
                    "message": "سفارش دیگر قابل پرداخت نیست.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Verify Mock Gateway
        verify_result = MockGateway.verify_payment(payment)

        if not verify_result["success"]:

            payment.status = "failed"

            payment.save(
                update_fields=[
                    "status",
                    "updated_at",
                ]
            )

            return Response(
                {
                    "status": False,
                    "message": "پرداخت تأیید نشد.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            payment = PaymentService.complete_payment(
                payment=payment,
                reference_id=verify_result["reference_id"],
            )

        except ValueError as e:
            return Response(
                {
                    "status": False,
                    "message": str(e),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.refresh_from_db()
        return Response(
            {
                "status": True,
                "message": "پرداخت با موفقیت انجام شد.",
                "data": {
                    "payment": PaymentSerializer(
                        payment
                    ).data,
                    "order_id": order.id,
                    "order_status": order.status,
                },
            },
            status=status.HTTP_200_OK,
        )
        
        
        
class MockPaymentFailedView(APIView):
    
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, authority):

        payment = (
            Payment.objects
            .select_for_update()
            .filter(
                authority=authority,
                user=request.user,
            )
            .first()
        )

        if not payment:
            return Response(
                {
                    "status": False,
                    "message": "پرداخت پیدا نشد.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if payment.status != "pending":
            return Response(
                {
                    "status": False,
                    "message": "این پرداخت دیگر قابل تغییر نیست.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment.status = "failed"

        payment.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return Response(
            {
                "status": True,
                "message": "پرداخت ناموفق ثبت شد.",
                "data": PaymentSerializer(payment).data,
            },
            status=status.HTTP_200_OK,
        )
        
        
        
class PaymentListView(APIView):
    
    permission_classes = [IsAuthenticated]

    def get(self, request):

        payments = (
            Payment.objects
            .filter(user=request.user)
            .select_related("order")
            .order_by("-created_at")
        )

        serializer = PaymentSerializer(
            payments,
            many=True
        )

        return Response(
            {
                "status": True,
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )
        
        
class PaymentDetailView(APIView):
    
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        payment = (
            Payment.objects
            .filter(
                id=pk,
                user=request.user,
            )
            .select_related("order")
            .first()
        )

        if not payment:
            return Response(
                {
                    "status": False,
                    "message": "پرداخت پیدا نشد.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = PaymentSerializer(payment)

        return Response(
            {
                "status": True,
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )
        
        
        
class PaymentRefundView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        payment = (
            Payment.objects
            .filter(
                id=pk,
                user=request.user
            )
            .first()
        )

        if not payment:
            return Response(
                {
                    "status": False,
                    "message": "پرداخت پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        try:

            result = PaymentService.refund_wallet_payment(
                payment=payment
            )

        except ValueError as e:

            return Response(
                {
                    "status": False,
                    "message": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "status": True,
                "message": "مبلغ سفارش با موفقیت مسترد شد.",
                "data": {
                    "payment": PaymentSerializer(
                        result["payment"]
                    ).data,

                    "order_id": result["order"].id,

                    "order_status": result["order"].status,

                    "wallet_balance": result["wallet"].balance,

                    "transaction_id": result["transaction"].id,
                }
            },
            status=status.HTTP_200_OK
        )