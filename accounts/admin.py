from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import (
    AdminPasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)
from django.core.exceptions import ValidationError
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import User


# ---------------------------------------------------------------
# Forms
# ---------------------------------------------------------------
class CustomUserCreationForm(UserCreationForm):
    """فرم ساخت کاربر جدید در پنل ادمین."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("phone", "email", "first_name", "last_name")

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        if phone and not phone.isdigit():
            raise ValidationError(_("شماره موبایل باید فقط شامل عدد باشد."))
        if phone and len(phone) != 11:
            raise ValidationError(_("شماره موبایل باید ۱۱ رقم باشد."))
        return phone


class CustomUserChangeForm(UserChangeForm):
    """فرم ویرایش کاربر در پنل ادمین."""

    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


# ---------------------------------------------------------------
# Inlines
# ---------------------------------------------------------------
# اگر بعداً مدل‌هایی مثل Address, Order, ... به User وصل کردی،
# اینجا inline اضافه کن. مثال:
#
# class AddressInline(admin.TabularInline):
#     model = Address
#     extra = 0
#     fields = ("title", "city", "address", "postal_code")
#     readonly_fields = ("created_at",)


# ---------------------------------------------------------------
# Admin
# ---------------------------------------------------------------
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # --- فرم‌ها ---
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    change_password_form = AdminPasswordChangeForm

    # --- نمایش در لیست ---
    list_display = (
        "phone",
        "full_name",
        "email",
        "is_active",
        "is_staff",
        "is_profile_completed",
        "date_joined",
    )
    list_display_links = ("phone", "full_name")
    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "is_profile_completed",
        "date_joined",
    )
    search_fields = ("phone", "email", "first_name", "last_name")
    ordering = ("-date_joined",)
    list_per_page = 25
    list_select_related = False
    date_hierarchy = "date_joined"

    # --- صفحه ویرایش ---
    readonly_fields = ("date_joined", "last_login", "avatar_preview")
    fieldsets = (
        (
            _("اطلاعات ورود"),
            {
                "fields": ("phone", "password"),
            },
        ),
        (
            _("اطلاعات شخصی"),
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "avatar",
                    "avatar_preview",
                ),
            },
        ),
        (
            _("وضعیت"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "is_profile_completed",
                ),
            },
        ),
        (
            _("دسترسی‌ها"),
            {
                "fields": ("groups", "user_permissions"),
                "classes": ("collapse",),
            },
        ),
        (
            _("تاریخ‌ها"),
            {
                "fields": ("last_login", "date_joined"),
                "classes": ("collapse",),
            },
        ),
    )

    # --- صفحه افزودن ---
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "phone",
                    "email",
                    "first_name",
                    "last_name",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )

    # --- اکشن‌ها ---
    actions = ("activate_users", "deactivate_users", "make_staff", "remove_staff")

    # -----------------------------------------------------------
    # محاسبه‌شده‌ها
    # -----------------------------------------------------------
    @admin.display(description=_("نام کامل"), ordering="first_name")
    def full_name(self, obj):
        name = f"{obj.first_name} {obj.last_name}".strip()
        return name or "—"

    @admin.display(description=_("پیش‌نمایش آواتار"))
    def avatar_preview(self, obj):
        if not obj.avatar:
            return "—"
        return format_html(
            '<img src="{}" style="max-height:120px;border-radius:8px;" />',
            obj.avatar.url,
        )

    # -----------------------------------------------------------
    # بهینه‌سازی کوئری‌ها
    # -----------------------------------------------------------
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("groups", "user_permissions")

    # -----------------------------------------------------------
    # اکشن‌ها
    # -----------------------------------------------------------
    @admin.action(description=_("فعال‌سازی کاربران انتخاب‌شده"))
    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} کاربر فعال شد.")

    @admin.action(description=_("غیرفعال‌سازی کاربران انتخاب‌شده"))
    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} کاربر غیرفعال شد.")

    @admin.action(description=_("تبدیل به کارمند"))
    def make_staff(self, request, queryset):
        updated = queryset.update(is_staff=True)
        self.message_user(request, f"{updated} کاربر به کارمند تبدیل شد.")

    @admin.action(description=_("حذف دسترسی کارمندی"))
    def remove_staff(self, request, queryset):
        updated = queryset.exclude(pk=request.user.pk).update(is_staff=False)
        self.message_user(request, f"{updated} کاربر از حالت کارمند خارج شد.")

    # -----------------------------------------------------------
    # جلوگیری از حذف خود
    # -----------------------------------------------------------
    def has_delete_permission(self, request, obj=None):
        if obj is not None and obj.pk == request.user.pk:
            return False
        return super().has_delete_permission(request, obj)