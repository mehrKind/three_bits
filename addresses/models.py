from django.conf import settings
from django.db import models


class Address(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="addresses",
        verbose_name="کاربر"
    )

    title = models.CharField(
        max_length=100,
        verbose_name="عنوان آدرس"
    )

    receiver_name = models.CharField(
        max_length=150,
        verbose_name="نام گیرنده"
    )

    phone = models.CharField(
        max_length=11,
        verbose_name="شماره تماس"
    )

    province = models.CharField(
        max_length=100,
        verbose_name="استان"
    )

    city = models.CharField(
        max_length=100,
        verbose_name="شهر"
    )

    address = models.TextField(
        verbose_name="آدرس"
    )

    postal_code = models.CharField(
        max_length=10,
        verbose_name="کد پستی"
    )

    is_default = models.BooleanField(
        default=False,
        verbose_name="آدرس پیش‌فرض"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "آدرس"
        verbose_name_plural = "آدرس‌ها"

        ordering = ["-is_default", "-created_at"]

    def __str__(self):
        return f"{self.title} - {self.receiver_name}"