from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    phone = models.CharField(
        max_length=11,
        unique=True,
        verbose_name="phone number"
    )

    email = models.EmailField(
        unique=True,
        null=True,
        blank=True
    )

    first_name = models.CharField(
        max_length=100,
        blank=True
    )

    last_name = models.CharField(
        max_length=100,
        blank=True
    )

    avatar = models.ImageField(
        upload_to="users/avatars/",
        null=True,
        blank=True
    )

    birth_date = models.DateField(null=True, blank=True)
    national_code = models.CharField(max_length=10, blank=True)
    notification_settings = models.JSONField(default=dict, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    date_joined = models.DateTimeField(
        default=timezone.now
    )
    
    is_profile_completed = models.BooleanField(
        default=False,
        verbose_name="پروفایل تکمیل شده"
    )

    objects = UserManager()

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.phone