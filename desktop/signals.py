from django.db.models.signals import post_save
from django.dispatch import receiver
from orders.models import OrderItem
from .models import ProductAccount, OnlineAllocation


@receiver(post_save, sender=OrderItem)
def capture_online_cost(sender, instance, created, raw=False, **kwargs):
    if not created or raw:
        return
    account = ProductAccount.objects.filter(product_id=instance.product_id).first()
    if account:
        OnlineAllocation.objects.create(item=instance, partner=account.partner, cost=account.cost)
