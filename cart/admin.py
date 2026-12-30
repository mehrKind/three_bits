from django.contrib import admin
# from django.utils.html import format_html
# from django.db.models import Sum, F, Count
# from .models import Cart, CartItem


# # ==================================================
# #                Inline برای CartItem
# # ==================================================
# class CartItemInline(admin.TabularInline):
#     model = CartItem
#     extra = 0
#     fields = ("product", "quantity", "line_total_display", "created_at")
#     readonly_fields = ("line_total_display", "created_at")
#     autocomplete_fields = ("product",)
#     show_change_link = True

#     @admin.display(description="جمع خط")
#     def line_total_display(self, obj):
#         if not obj.pk or not obj.product_id:
#             return "-"
#         try:
#             total = obj.product.price * obj.quantity
#         except Exception:
#             return "-"
#         return format_html(
#             '<span style="font-family: monospace;">{}</span>',
#             f"{total:,}",
#         )


# # ==================================================
# #                    CartAdmin
# # ==================================================
# @admin.register(Cart)
# class CartAdmin(admin.ModelAdmin):
#     list_display = (
#         "id",
#         "user_link",
#         "items_count",
#         "total_quantity",
#         "total_price_display",
#         "updated_at",
#         "created_at",
#     )

#     list_display_links = ("id", "user_link")

#     list_filter = ("created_at", "updated_at")

#     search_fields = (
#         "user__phone",
#         "user__username",
#         "user__email",
#     )

#     readonly_fields = (
#         "created_at",
#         "updated_at",
#         "total_price_display",
#         "items_count",
#         "total_quantity",
#     )

#     fieldsets = (
#         ("کاربر", {
#             "fields": ("user",)
#         }),
#         ("خلاصه سبد", {
#             "fields": ("items_count", "total_quantity", "total_price_display")
#         }),
#         ("زمان‌ها", {
#             "fields": ("created_at", "updated_at"),
#             "classes": ("collapse",),
#         }),
#     )

#     inlines = (CartItemInline,)

#     list_per_page = 25

#     ordering = ("-updated_at",)

#     list_select_related = ("user",)

#     # ---------- بهینه‌سازی کوئری لیست ----------
#     def get_queryset(self, request):
#         qs = super().get_queryset(request)
#         return qs.select_related("user").annotate(
#             _items_count=Count("items", distinct=True),
#             _total_quantity=Sum("items__quantity"),
#         )

#     # ==================================================
#     #                متدهای نمایشی
#     # ==================================================

#     @admin.display(description="کاربر", ordering="user__phone")
#     def user_link(self, obj):
#         if not obj.user_id:
#             return "-"
#         return format_html(
#             '<a href="/admin/{}/{}/{}/change/">{}</a>',
#             obj.user._meta.app_label,
#             obj.user._meta.model_name,
#             obj.user.pk,
#             getattr(obj.user, "phone", str(obj.user)),
#         )

#     @admin.display(description="تعداد آیتم", ordering="_items_count")
#     def items_count(self, obj):
#         # اگر annotate شده باشد از آن استفاده می‌کنیم
#         val = getattr(obj, "_items_count", None)
#         if val is None:
#             val = obj.items.count()
#         return val

#     @admin.display(description="تعداد کل", ordering="_total_quantity")
#     def total_quantity(self, obj):
#         val = getattr(obj, "_total_quantity", None)
#         if val is None:
#             val = obj.items.aggregate(s=Sum("quantity"))["s"] or 0
#         return val

#     @admin.display(description="مبلغ کل")
#     def total_price_display(self, obj):
#         try:
#             total = sum(
#                 (item.product.price or 0) * item.quantity
#                 for item in obj.items.select_related("product")
#             )
#         except Exception:
#             return "-"
#         return format_html(
#             '<b style="font-family: monospace;">{}</b>',
#             f"{total:,} تومان",
#         )

#     # ---------- اکشن‌ها ----------
#     actions = ("clear_items",)

#     @admin.action(description="خالی کردن سبدهای انتخاب‌شده")
#     def clear_items(self, request, queryset):
#         count = CartItem.objects.filter(cart__in=queryset).delete()[0]
#         self.message_user(
#             request,
#             f"{count} آیتم از سبدهای انتخابی حذف شد.",
#         )


# # ==================================================
# #                 CartItemAdmin
# # ==================================================
# @admin.register(CartItem)
# class CartItemAdmin(admin.ModelAdmin):
#     list_display = (
#         "id",
#         "cart_link",
#         "product_link",
#         "quantity",
#         "unit_price_display",
#         "line_total_display",
#         "created_at",
#     )

#     list_display_links = ("id", "product_link")

#     list_filter = ("created_at", "updated_at")

#     search_fields = (
#         "cart__user__phone",
#         "cart__user__username",
#         "product__name",
#     )

#     autocomplete_fields = ("cart", "product")

#     readonly_fields = (
#         "created_at",
#         "updated_at",
#         "unit_price_display",
#         "line_total_display",
#     )

#     fieldsets = (
#         ("سبد و محصول", {
#             "fields": ("cart", "product", "quantity")
#         }),
#         ("قیمت", {
#             "fields": ("unit_price_display", "line_total_display")
#         }),
#         ("زمان‌ها", {
#             "fields": ("created_at", "updated_at"),
#             "classes": ("collapse",),
#         }),
#     )

#     list_per_page = 30

#     ordering = ("-created_at",)

#     list_select_related = ("cart", "cart__user", "product")

#     # ==================================================
#     #                متدهای نمایشی
#     # ==================================================

#     @admin.display(description="سبد", ordering="cart__user__phone")
#     def cart_link(self, obj):
#         if not obj.cart_id:
#             return "-"
#         return format_html(
#             '<a href="/admin/{}/{}/{}/change/">{}</a>',
#             obj.cart._meta.app_label,
#             obj.cart._meta.model_name,
#             obj.cart.pk,
#             f"سبد #{obj.cart.pk}",
#         )

#     @admin.display(description="محصول", ordering="product__name")
#     def product_link(self, obj):
#         if not obj.product_id:
#             return "-"
#         return format_html(
#             '<a href="/admin/{}/{}/{}/change/">{}</a>',
#             obj.product._meta.app_label,
#             obj.product._meta.model_name,
#             obj.product.pk,
#             obj.product.name,
#         )

#     @admin.display(description="قیمت واحد", ordering="product__price")
#     def unit_price_display(self, obj):
#         if not obj.product_id:
#             return "-"
#         return format_html(
#             '<span style="font-family: monospace;">{}</span>',
#             f"{obj.product.price or 0:,}",
#         )

#     @admin.display(description="جمع")
#     def line_total_display(self, obj):
#         if not obj.product_id:
#             return "-"
#         total = (obj.product.price or 0) * obj.quantity
#         return format_html(
#             '<b style="font-family: monospace;">{}</b>',
#             f"{total:,}",
#         )

#     # ==================================================
#     #           بهینه‌سازی ذخیره و اکشن‌ها
#     # ==================================================

#     def get_queryset(self, request):
#         return super().get_queryset(request).select_related(
#             "cart", "cart__user", "product"
#         )

#     actions = ("increase_quantity", "decrease_quantity")

#     @admin.action(description="افزایش تعداد (+1)")
#     def increase_quantity(self, request, queryset):
#         updated = queryset.update(quantity=F("quantity") + 1)
#         self.message_user(request, f"تعداد {updated} آیتم افزایش یافت.")

#     @admin.action(description="کاهش تعداد (-1)")
#     def decrease_quantity(self, request, queryset):
#         # جلوگیری از منفی شدن
#         updated = queryset.filter(quantity__gt=1).update(quantity=F("quantity") - 1)
#         self.message_user(request, f"تعداد {updated} آیتم کاهش یافت.")