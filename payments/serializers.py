from rest_framework import serializers

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):

    status_label = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    gateway_label = serializers.CharField(
        source="get_gateway_display",
        read_only=True,
    )

    class Meta:
        model = Payment

        fields = [
            "id",
            "order",
            "amount",
            "gateway",
            "gateway_label",
            "status",
            "status_label",
            "authority",
            "reference_id",
            "paid_at",
            "description",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields