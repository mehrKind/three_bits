from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from catalog.models import Product
from .models import Cart
from .serializers import CartSerializer, CartAddSerializer, CartQuantitySerializer


def locked_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return Cart.objects.select_for_update().get(pk=cart.pk)


def cart_response(cart, request, message=None):
    cart = Cart.objects.prefetch_related("items__product__images").get(pk=cart.pk)
    return Response({"status": True, "message": message, "data": CartSerializer(cart, context={"request": request}).data})


class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from orders.services import OrderService
        OrderService.expire_user_orders(request.user)
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart_response(cart, request)


class CartAddView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = CartAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        from orders.services import OrderService
        OrderService.expire_due_orders(product_ids=[serializer.validated_data["product_id"]])
        cart = locked_cart(request.user)
        product = get_object_or_404(Product.objects.select_for_update(), pk=serializer.validated_data["product_id"], is_active=True)
        item = cart.items.filter(product=product).first()
        quantity = serializer.validated_data["quantity"] + (item.quantity if item else 0)
        if quantity > product.stock:
            raise ValidationError({"message": "موجودی محصول کافی نیست."})
        if item:
            item.quantity = quantity
            item.save(update_fields=["quantity", "updated_at"])
        else:
            cart.items.create(product=product, quantity=quantity)
        return cart_response(cart, request, "محصول به سبد خرید اضافه شد.")


class CartItemUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def patch(self, request, pk):
        serializer = CartQuantitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = locked_cart(request.user)
        item = get_object_or_404(cart.items, pk=pk)
        product = Product.objects.select_for_update().get(pk=item.product_id)
        quantity = serializer.validated_data["quantity"]
        if not product.is_active or quantity > product.stock:
            raise ValidationError({"message": "محصول غیرفعال است یا موجودی کافی ندارد."})
        item.quantity = quantity
        item.save(update_fields=["quantity", "updated_at"])
        return cart_response(cart, request, "تعداد محصول تغییر کرد.")


class CartItemDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def delete(self, request, pk):
        cart = locked_cart(request.user)
        get_object_or_404(cart.items, pk=pk).delete()
        return cart_response(cart, request, "محصول از سبد خرید حذف شد.")


class CartClearView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def delete(self, request):
        cart = locked_cart(request.user)
        cart.items.all().delete()
        return cart_response(cart, request, "سبد خرید خالی شد.")
