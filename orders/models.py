from django.conf import settings
from django.db import models


class Order(models.Model):

    request_id = models.UUIDField(null=True, blank=True, editable=False)

    STATUS_CHOICES = [
        ("pending", "در انتظار پرداخت"),
        ("paid", "پرداخت شده"),
        ("processing", "در حال پردازش"),
        ("shipped", "ارسال شده"),
        ("delivered", "تحویل داده شده"),
        ("cancelled", "لغو شده"),
        ("refunded", "مسترد شده"),
        ("expired", "منقضی شده"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="کاربر"
    )

    address = models.ForeignKey(
        "addresses.Address",
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="آدرس"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        verbose_name="وضعیت"
    )

    # =========================
    # Snapshot اطلاعات گیرنده
    # =========================

    receiver_name = models.CharField(
        max_length=150,
        verbose_name="نام گیرنده"
    )

    receiver_phone = models.CharField(
        max_length=11,
        verbose_name="شماره تماس گیرنده"
    )

    province = models.CharField(
        max_length=100,
        verbose_name="استان"
    )

    city = models.CharField(
        max_length=100,
        verbose_name="شهر"
    )

    address_text = models.TextField(
        verbose_name="آدرس",
    )

    postal_code = models.CharField(
        max_length=10,
        verbose_name="کد پستی"
    )

    # =========================
    # قیمت‌ها
    # =========================

    subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        verbose_name="مجموع کالاها"
    )

    discount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        verbose_name="تخفیف"
    )

    shipping_cost = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        verbose_name="هزینه ارسال"
    )

    total_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        verbose_name="مبلغ نهایی"
    )

    # =========================
    # Dates
    # =========================

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان انقضای پرداخت"
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "request_id"], name="unique_user_checkout_request")]

        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

        ordering = [
            "-created_at"
        ]

    def __str__(self):

        return f"سفارش #{self.id}"
    



class OrderItem(models.Model):
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.PROTECT,
        related_name="order_items"
    )

    # Snapshot اطلاعات محصول
    product_name = models.CharField(
        max_length=255
    )

    product_model = models.CharField(
        max_length=255,
        blank=True
    )

    # Snapshot قیمت
    price = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    quantity = models.PositiveIntegerField(
        default=1
    )

    total_price = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    class Meta:

        ordering = [
            "id"
        ]

    def __str__(self):

        return (
            f"{self.product_name} × "
            f"{self.quantity}"
        )