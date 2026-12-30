from django.contrib import admin
from .forms import ProductAdminForm
from .models import (
    Category,
    Brand,
    Attribute,
    AttributeOption,
    Product,
    ProductAttributeValue, ProductImage
)

from django.http import JsonResponse
from django.urls import path
from desktop.models import ProductAccount
from .barcodes import barcode_svg
from django.http import HttpResponse
from django.utils.html import escape


class ProductAccountInline(admin.StackedInline):
    model = ProductAccount
    fields = ['partner', 'cost', 'initial_stock', 'opening_balance']
    extra = 1
    max_num = 1
    can_delete = False

    def get_readonly_fields(self, request, obj=None):
        return self.fields if obj and ProductAccount.objects.filter(product=obj).exists() else ['initial_stock', 'opening_balance']

class AttributeOptionInline(
    admin.TabularInline
):
    model = AttributeOption

    extra = 1

    fields = [
        "value",
        "sort_order",
        "is_active",
    ]


@admin.register(Attribute)
class AttributeAdmin(admin.ModelAdmin):

    list_display = [
        "name",
        "category",
        "attribute_type",
        "is_required",
        "is_active",
        "sort_order",
    ]

    list_filter = [
        "category",
        "attribute_type",
        "is_required",
        "is_active",
    ]

    search_fields = [
        "name",
        "slug",
    ]

    prepopulated_fields = {
        "slug": ("name",)
    }

    inlines = [
        AttributeOptionInline
    ]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = [
        "name",
        "parent",
        "is_active",
        "created_at",
    ]

    list_filter = [
        "is_active",
    ]

    search_fields = [
        "name",
        "slug",
    ]

    prepopulated_fields = {
        "slug": ("name",)
    }


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):

    list_display = [
        "name",
        "is_active",
        "created_at",
    ]

    list_filter = [
        "is_active",
    ]

    search_fields = [
        "name",
        "slug",
    ]

    prepopulated_fields = {
        "slug": ("name",)
    }


class ProductImageInline(
    admin.TabularInline
):

    model = ProductImage

    extra = 1

    fields = [
        "image",
        "alt",
        "is_primary",
        "sort_order",
    ]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for obj in instances:
            if isinstance(obj, ProductAccount) and not obj.pk:
                obj.initial_stock = form.instance.stock
                obj.opening_balance = change
            obj.save()
        formset.save_m2m()
    readonly_fields = ['barcode']
    actions = ['print_labels']

    @admin.action(description='چاپ لیبل بارکد محصولات انتخاب‌شده')
    def print_labels(self, request, queryset):
        labels = ''.join(f'<article><h4>{escape(p.name)}</h4>{barcode_svg(p.barcode)}<p>{p.price:,} تومان</p></article>' for p in queryset)
        return HttpResponse('<html dir="rtl"><meta charset="utf-8"><title>لیبل محصولات — Ctrl+P</title><style>body{font-family:Tahoma;display:flex;flex-wrap:wrap;gap:4mm}article{width:58mm;padding:3mm;border:1px dashed #aaa;break-inside:avoid;text-align:center}svg{width:100%;height:20mm}h4,p{margin:2mm;font-size:10px}@media print{article{border:0}body{margin:0}}</style>' + labels + '</html>')

    form = ProductAdminForm
    
    inlines = [
        ProductImageInline, ProductAccountInline
    ]

    list_display = [
        "name",
        "model",
        "category",
        "brand",
        "price",
        "stock",
        "is_active",
        "created_at",
    ]

    list_filter = [
        "category",
        "brand",
        "is_active",
    ]

    search_fields = [
        "name",
        "model",
        "sku",
    ]

    prepopulated_fields = {
        "slug": ("name",)
    }

    def save_model(
        self,
        request,
        obj,
        form,
        change
    ):
        """
        ابتدا Product را ذخیره می‌کنیم
        """

        super().save_model(
            request,
            obj,
            form,
            change
        )

        # حذف ویژگی‌های قبلی
        ProductAttributeValue.objects.filter(
            product=obj
        ).delete()

        # ذخیره ویژگی‌های جدید
        for field_name, value in form.cleaned_data.items():

            if not field_name.startswith(
                "attribute_"
            ):
                continue

            attribute_id = field_name.replace(
                "attribute_",
                ""
            )

            try:
                attribute = Attribute.objects.get(
                    id=attribute_id,
                    category=obj.category,
                    is_active=True
                )
            except Attribute.DoesNotExist:
                continue

            # Boolean
            if attribute.attribute_type == "boolean":

                value = (
                    "true"
                    if value
                    else "false"
                )

            # اگر مقدار خالی بود ذخیره نکن
            if value in [
                None,
                ""
            ]:
                continue

            ProductAttributeValue.objects.create(
                product=obj,
                attribute=attribute,
                value=str(value)
            )
                        
    def _get_category_id(self, request, obj=None):
        # اولویت: POST > GET (بعد از reload با جاوااسکریپت) > خود محصول
        category_id = request.POST.get("category") or request.GET.get("category")

        if not category_id and obj:
            category_id = obj.category_id

        return category_id

    def _dynamic_field_names(self, request, obj=None):
        category_id = self._get_category_id(request, obj)

        if not category_id:
            return []

        ids = Attribute.objects.filter(
            category_id=category_id,
            is_active=True,
        ).order_by("sort_order", "id").values_list("id", flat=True)

        return [f"attribute_{i}" for i in ids]

    def get_fieldsets(self, request, obj=None):
        fieldsets = list(super().get_fieldsets(request, obj))

        names = self._dynamic_field_names(request, obj)

        if names:
            fieldsets.append(
                ("ویژگی‌ها", {"fields": names})
            )

        return fieldsets

    def get_form(self, request, obj=None, **kwargs):
        # فیلدهای داینامیک در Meta نیستند و modelform_factory
        # با آن‌ها خطای FieldError می‌دهد؛ پس از لیست حذفشان می‌کنیم
        fields = kwargs.get("fields")

        if fields:
            kwargs["fields"] = [
                f for f in fields if not f.startswith("attribute_")
            ]

        form_class = super().get_form(request, obj, **kwargs)

        # کلاس فرم در هر درخواست تازه ساخته می‌شود، پس این امن است
        form_class.request_category_id = self._get_category_id(request, obj)

        return form_class
