from django.contrib import admin
from django.utils.html import format_html
from .models import Address


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    # ---------- نمایش در لیست ----------
    list_display = (
        "id",
        "title",
        "user",
        "receiver_name",
        "phone",
        "province",
        "city",
        "postal_code_short",
        "is_default_badge",
        "created_at",
    )

    list_display_links = ("id", "title")

    # ---------- فیلترها ----------
    list_filter = (
        "is_default",
        "province",
        "city",
        "created_at",
    )

    # ---------- جستجو ----------
    search_fields = (
        "title",
        "receiver_name",
        "phone",
        "postal_code",
        "address",
        "province",
        "city",
        "user__username",
        "user__email",
        "user__phone",  # اگر فیلد phone در User داری
    )

    # ---------- فرم ویرایش ----------
    fieldsets = (
        ("اطلاعات کاربر", {
            "fields": ("user",)
        }),
        ("اطلاعات گیرنده", {
            "fields": ("title", "receiver_name", "phone")
        }),
        ("موقعیت مکانی", {
            "fields": ("province", "city", "address", "postal_code")
        }),
        ("تنظیمات", {
            "fields": ("is_default",)
        }),
        ("زمان‌ها", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    readonly_fields = ("created_at", "updated_at")

    # ---------- مرتب‌سازی پیش‌فرض ----------
    ordering = ("-is_default", "-created_at")

    # ---------- تعداد در هر صفحه ----------
    list_per_page = 25

    # ---------- بهینه‌سازی کوئری ----------
    list_select_related = ("user",)

    # ---------- اکشن‌ها ----------
    actions = ("make_default", "unset_default")

    # ==================================================
    #                 متدهای نمایشی
    # ==================================================

    @admin.display(description="کد پستی", ordering="postal_code")
    def postal_code_short(self, obj):
        if not obj.postal_code:
            return "-"
        return format_html(
            '<span style="font-family: monospace;">{}</span>',
            obj.postal_code,
        )

    @admin.display(description="پیش‌فرض؟", ordering="-is_default", boolean=False)
    def is_default_badge(self, obj):
        if obj.is_default:
            return format_html(
                '<span style="background:#28a745;color:#fff;'
                'padding:2px 8px;border-radius:6px;font-size:11px;">'
                'پیش‌فرض</span>'
            )
        return format_html(
            '<span style="background:#e0e0e0;color:#666;'
            'padding:2px 8px;border-radius:6px;font-size:11px;">'
            'عادی</span>'
        )

    # ==================================================
    #                 اکشن‌ها
    # ==================================================

    @admin.action(description="انتخاب به‌عنوان آدرس پیش‌فرض کاربر")
    def make_default(self, request, queryset):
        updated = 0
        for address in queryset:
            # بقیه آدرس‌های همان کاربر را غیر پیش‌فرض کن
            Address.objects.filter(user=address.user).exclude(pk=address.pk).update(
                is_default=False
            )
            if not address.is_default:
                address.is_default = True
                address.save(update_fields=["is_default"])
                updated += 1

        self.message_user(
            request,
            f"{updated} آدرس به‌عنوان پیش‌فرض علامت‌گذاری شد.",
        )

    @admin.action(description="لغو پیش‌فرض بودن")
    def unset_default(self, request, queryset):
        updated = queryset.update(is_default=False)
        self.message_user(
            request,
            f"پیش‌فرض بودن {updated} آدرس لغو شد.",
        )

    # ==================================================
    #        جلوگیری از ذخیره چند آدرس پیش‌فرض
    # ==================================================

    def save_model(self, request, obj, form, change):
        # اگر این آدرس پیش‌فرض است، بقیه آدرس‌های کاربر را غیرپیش‌فرض کن
        super().save_model(request, obj, form, change)
        if obj.is_default:
            Address.objects.filter(user=obj.user).exclude(pk=obj.pk).update(
                is_default=False
            )