
from django.conf import settings
from django.db import models


class Wallet(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="wallet",
        verbose_name="کاربر",
    )

    balance = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        verbose_name="موجودی",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "کیف پول"
        verbose_name_plural = "کیف پول‌ها"

    def __str__(self):
        return f"کیف پول {self.user} - {self.balance}"


class WalletTransaction(models.Model):
    TYPE_CHOICES = [
        ("credit", "افزایش موجودی"),
        ("debit", "کاهش موجودی"),
    ]

    SOURCE_CHOICES = [
        ("top_up", "شارژ کیف پول"),
        ("order", "پرداخت سفارش"),
        ("refund", "بازگشت وجه"),
        ("admin", "تغییر توسط مدیر"),
    ]

    STATUS_CHOICES = [
        ("pending", "در انتظار"),
        ("success", "موفق"),
        ("failed", "ناموفق"),
    ]

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.PROTECT,
        related_name="transactions",
        verbose_name="کیف پول",
    )

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.PROTECT,
        related_name="wallet_transactions",
        null=True,
        blank=True,
        verbose_name="سفارش",
    )

    transaction_type = models.CharField(
        max_length=10,
        choices=TYPE_CHOICES,
        verbose_name="نوع تراکنش",
    )

    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        verbose_name="منبع تراکنش",
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="pending",
        verbose_name="وضعیت",
    )

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        verbose_name="مبلغ",
    )

    balance_after = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="موجودی پس از تراکنش",
    )

    description = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="توضیحات",
    )

    reference_id = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        verbose_name="شناسه پیگیری",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "تراکنش کیف پول"
        verbose_name_plural = "تراکنش‌های کیف پول"
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.get_transaction_type_display()} - "
            f"{self.amount}"
        )