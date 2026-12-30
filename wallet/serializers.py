from decimal import Decimal

from rest_framework import serializers

from .models import Wallet, WalletTransaction


class WalletTransactionSerializer(serializers.ModelSerializer):
    transaction_type_label = serializers.CharField(
        source="get_transaction_type_display",
        read_only=True,
    )

    source_label = serializers.CharField(
        source="get_source_display",
        read_only=True,
    )

    status_label = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    order_id = serializers.IntegerField(
        source="order.id",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = WalletTransaction

        fields = [
            "id",
            "transaction_type",
            "transaction_type_label",
            "source",
            "source_label",
            "status",
            "status_label",
            "amount",
            "balance_after",
            "order_id",
            "description",
            "reference_id",
            "created_at",
        ]

        read_only_fields = fields


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet

        fields = [
            "id",
            "balance",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields


class WalletTopUpSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        min_value=Decimal("1.00"),
    )

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "مبلغ شارژ باید بیشتر از صفر باشد."
            )

        return value