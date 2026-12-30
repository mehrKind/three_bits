
from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(
        source="product.id",
        read_only=True,
    )

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product_id",
            "product_name",
            "product_model",
            "price",
            "quantity",
            "total_price",
        ]
        read_only_fields = fields


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(
        many=True,
        read_only=True,
    )

    status_label = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "status_label",
            "receiver_name",
            "receiver_phone",
            "province",
            "city",
            "address_text",
            "postal_code",
            "subtotal",
            "discount",
            "shipping_cost",
            "total_price",
            "items",
            "created_at",
            "expires_at",
            "updated_at",
        ]
        read_only_fields = fields

from cart.serializers import PositiveIntegerField


class CreateOrderSerializer(serializers.Serializer):
    address_id = PositiveIntegerField()
    request_id = serializers.UUIDField(required=False)
    cart_signature = serializers.CharField(min_length=64, max_length=64, required=False)
