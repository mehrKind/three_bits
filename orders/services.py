from django.db import transaction
from django.utils import timezone

from catalog.models import Product
from .models import Order


class OrderService:

    @staticmethod
    def expire_due_orders(product_ids=None):
        orders = Order.objects.filter(status="pending", expires_at__lte=timezone.now())
        if product_ids is not None:
            orders = orders.filter(items__product_id__in=product_ids).distinct()
        for order_id in list(orders.values_list("id", flat=True)):
            OrderService.expire_order(order_id)

    @staticmethod
    def expire_user_orders(user):
        ids = Order.objects.filter(user=user, status="pending", expires_at__lte=timezone.now()).values_list("id", flat=True)
        for order_id in list(ids):
            OrderService.expire_order(order_id)


    @staticmethod
    @transaction.atomic
    def expire_order(order_id):

        order = (
            Order.objects
            .select_for_update()
            .get(id=order_id)
        )

        # فقط سفارش pending قابل انقضاست
        if order.status != "pending":
            return order

        # هنوز زمان پرداخت تمام نشده
        if not order.expires_at:
            return order

        if order.expires_at > timezone.now():
            return order

        # -----------------------------
        # Restore product stock
        # -----------------------------

        for item in order.items.order_by("product_id"):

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
        # Expire order
        # -----------------------------

        order.payments.filter(status="pending").update(status="cancelled")
        order.status = "expired"

        order.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return order