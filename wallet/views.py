from django.db import transaction

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Wallet, WalletTransaction
from .serializers import (
    WalletSerializer,
    WalletTransactionSerializer,
    WalletTopUpSerializer,
)


class WalletDetailView(APIView):
    permission_classes = [IsAuthenticated]

    # =========================================
    # دریافت موجودی کیف پول
    #
    # GET /api/v1/wallet/
    # =========================================

    def get(self, request):

        wallet, created = Wallet.objects.get_or_create(
            user=request.user,
        )

        return Response(
            {
                "status": True,
                "data": WalletSerializer(wallet).data,
            },
            status=status.HTTP_200_OK,
        )


class WalletTransactionListView(APIView):
    permission_classes = [IsAuthenticated]

    # =========================================
    # تاریخچه تراکنش‌ها
    #
    # GET /api/v1/wallet/transactions/
    # =========================================

    def get(self, request):

        wallet = Wallet.objects.filter(
            user=request.user,
        ).first()

        if not wallet:
            return Response(
                {
                    "status": True,
                    "data": [],
                },
                status=status.HTTP_200_OK,
            )

        transactions = (
            wallet.transactions
            .select_related("order")
            .order_by("-created_at")
        )

        serializer = WalletTransactionSerializer(
            transactions,
            many=True,
        )

        return Response(
            {
                "status": True,
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class WalletTopUpView(APIView):
    permission_classes = [IsAuthenticated]

    # =========================================
    # شارژ تستی کیف پول
    #
    # POST /api/v1/wallet/top-up/
    #
    # Body:
    # {
    #     "amount": 500000
    # }
    # =========================================

    @transaction.atomic
    def post(self, request):

        # -----------------------------------------
        # 1. اعتبارسنجی مبلغ
        # -----------------------------------------

        serializer = WalletTopUpSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data["amount"]

        # -----------------------------------------
        # 2. دریافت و قفل کیف پول
        # -----------------------------------------
        #
        # اگر کیف پول وجود نداشته باشد ساخته می‌شود.
        #

        wallet, created = Wallet.objects.select_for_update().get_or_create(
            user=request.user,
        )

        # -----------------------------------------
        # 3. موجودی جدید
        # -----------------------------------------

        old_balance = wallet.balance

        new_balance = old_balance + amount

        # -----------------------------------------
        # 4. افزایش موجودی
        # -----------------------------------------

        wallet.balance = new_balance

        wallet.save(
            update_fields=[
                "balance",
                "updated_at",
            ]
        )

        # -----------------------------------------
        # 5. ثبت تراکنش
        # -----------------------------------------

        wallet_transaction = WalletTransaction.objects.create(
            wallet=wallet,

            transaction_type="credit",
            source="top_up",
            status="success",

            amount=amount,
            balance_after=new_balance,

            description="شارژ تستی کیف پول",

            reference_id="",
        )

        # -----------------------------------------
        # 6. پاسخ
        # -----------------------------------------

        return Response(
            {
                "status": True,
                "message": "کیف پول با موفقیت شارژ شد.",

                "data": {
                    "wallet": WalletSerializer(wallet).data,

                    "transaction": WalletTransactionSerializer(
                        wallet_transaction
                    ).data,
                },
            },
            status=status.HTTP_200_OK,
        )
            
        
