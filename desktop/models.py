from django.conf import settings
from django.db import models


class ProductAccount(models.Model):
    # Each SKU represents one owner and purchase batch. Public Product stays unchanged.
    product = models.OneToOneField('catalog.Product', on_delete=models.PROTECT, related_name='accounting')
    partner = models.PositiveSmallIntegerField(choices=[(0, 'شریک اول'), (1, 'شریک دوم'), (2, 'شریک سوم')])
    cost = models.DecimalField(max_digits=15, decimal_places=0)
    initial_stock = models.PositiveIntegerField()
    opening_balance = models.BooleanField(default=False)
    received_at = models.DateTimeField(auto_now_add=True)


class CounterSale(models.Model):
    request_id = models.UUIDField(unique=True)
    cashier = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    # Immutable owner, cost and sale price snapshots, created exclusively server-side.
    lines = models.JSONField()
    payload = models.JSONField()


class OnlineAllocation(models.Model):
    item = models.OneToOneField('orders.OrderItem', on_delete=models.PROTECT, related_name='accounting')
    partner = models.PositiveSmallIntegerField()
    cost = models.DecimalField(max_digits=15, decimal_places=0)
