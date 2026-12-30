from django.conf import settings
from django.db import models


class Payment(models.Model):

    GATEWAY_CHOICES = [
        ("wallet", "کیف پول"),
        ("mock", "درگاه تستی"),
        ("zarinpal", "زرین‌پال"),
        ("idpay", "آیدی‌پی"),
    ]

    STATUS_CHOICES = [
        ("pending", "در انتظار پرداخت"),
        ("success", "موفق"),
        ("failed", "ناموفق"),
        ("cancelled", "لغو شده"),
        ("refunded", "مسترد شده"),
    ]

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name="سفارش",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name="کاربر",
    )

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        verbose_name="مبلغ",
    )

    gateway = models.CharField(
        max_length=20,
        choices=GATEWAY_CHOICES,
        default="mock",
        verbose_name="درگاه",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        verbose_name="وضعیت",
    )

    authority = models.CharField(
        max_length=255,
        blank=True,
        db_index=True,
        verbose_name="شناسه درخواست درگاه",
    )

    reference_id = models.CharField(
        max_length=255,
        blank=True,
        db_index=True,
        verbose_name="شناسه تراکنش",
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان پرداخت",
    )

    description = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="توضیحات",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="زمان ایجاد",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="آخرین بروزرسانی",
    )

    class Meta:
        verbose_name = "پرداخت"
        verbose_name_plural = "پرداخت‌ها"
        ordering = ["-created_at"]

    def __str__(self):
        return f"پرداخت #{self.id} - سفارش #{self.order_id}"