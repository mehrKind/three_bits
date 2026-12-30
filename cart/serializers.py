import hashlib
import json
import re
from rest_framework import serializers
from .models import (
    CartItem,
    Cart
)


class CartItemSerializer(
    serializers.ModelSerializer
):

    product_name = serializers.CharField(
        source="product.name",
        read_only=True
    )

    product_price = serializers.DecimalField(
        source="product.price",
        max_digits=15,
        decimal_places=0,
        read_only=True
    )

    stock = serializers.IntegerField(source="product.stock", read_only=True)
    is_active = serializers.BooleanField(source="product.is_active", read_only=True)

    product_image = serializers.SerializerMethodField()

    total_price = serializers.SerializerMethodField()

    class Meta:

        model = CartItem

        fields = [
            "id",
            "product",
            "product_name",
            "product_price",
            "product_image",
            "stock",
            "is_active",
            "quantity",
            "total_price",
        ]

        read_only_fields = [
            "id",
            "product_name",
            "product_price",
            "product_image",
            "stock",
            "is_active",
            "total_price",
        ]

    def get_product_image(
        self,
        obj
    ):

        image = (
            obj.product.images
            .filter(
                is_primary=True
            )
            .first()
        )

        if not image:

            image = (
                obj.product.images
                .order_by("sort_order", "id")
                .first()
            )

        if not image:

            return None

        request = self.context.get(
            "request"
        )

        if request:

            return request.build_absolute_uri(
                image.image.url
            )

        return image.image.url

    def get_total_price(
        self,
        obj
    ):

        return (
            obj.product.price
            * obj.quantity
        )
        
        
        
class CartSerializer(
    serializers.ModelSerializer
):

    items = CartItemSerializer(
        many=True,
        read_only=True
    )

    total_price = serializers.SerializerMethodField()

    signature = serializers.SerializerMethodField()

    def get_signature(self, obj):
        return cart_signature(obj.items.all())

    total_items = serializers.SerializerMethodField()

    class Meta:

        model = Cart

        fields = [
            "id",
            "items",
            "total_items",
            "signature",
            "total_price",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "items",
            "total_items",
            "signature",
            "total_price",
            "created_at",
            "updated_at",
        ]

    def get_total_items(
        self,
        obj
    ):

        return sum(
            item.quantity
            for item in obj.items.all()
        )

    def get_total_price(
        self,
        obj
    ):

        return sum(
            item.product.price
            * item.quantity
            for item in obj.items.all()
        )
        
        

def cart_signature(items):
    rows = sorted((item.id, item.product_id, item.quantity, str(item.product.price), item.product.is_active) for item in items)
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


class PositiveIntegerField(serializers.IntegerField):
    def __init__(self, **kwargs):
        super().__init__(min_value=1, max_value=2147483647, **kwargs)

    def to_internal_value(self, data):
        if isinstance(data, (bool, float)) or not re.fullmatch(r"[0-9]+", str(data).strip()):
            self.fail("invalid")
        return super().to_internal_value(data)


class CartAddSerializer(serializers.Serializer):
    product_id = PositiveIntegerField()
    quantity = PositiveIntegerField(default=1)


class CartQuantitySerializer(serializers.Serializer):
    quantity = PositiveIntegerField()
