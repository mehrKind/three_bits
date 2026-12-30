from django.core.management.base import BaseCommand
from django.utils import timezone

from orders.models import Order
from orders.services import OrderService


class Command(BaseCommand):

    help = "Expire pending orders and restore product stock"

    def handle(self, *args, **options):

        orders = (
            Order.objects
            .filter(
                status="pending",
                expires_at__isnull=False,
                expires_at__lte=timezone.now(),
            )
            .values_list("id", flat=True)
        )

        expired_count = 0

        for order_id in orders:

            try:
                order = OrderService.expire_order(order_id)

                if order.status == "expired":
                    expired_count += 1

            except Order.DoesNotExist:
                continue

        self.stdout.write(
            self.style.SUCCESS(
                f"{expired_count} order(s) expired successfully."
            )
        )