from django.db import models
from django.conf import settings
from .barcodes import generate_barcode

class Category(models.Model):

    name = models.CharField(
        max_length=100,
        verbose_name="نام دسته"
    )

    slug = models.SlugField(
        max_length=120,
        unique=True,
        allow_unicode=True,
        verbose_name="اسلاگ"
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="دسته والد"
    )

    description = models.TextField(
        blank=True,
        null=True,
        verbose_name="توضیحات"
    )

    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        verbose_name="تصویر"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ["name"]

    def __str__(self):
        return self.name
    
    
    
class Brand(models.Model):
    
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="نام برند"
    )

    slug = models.SlugField(
        max_length=120,
        unique=True,
        allow_unicode=True,
        verbose_name="اسلاگ"
    )

    logo = models.ImageField(
        upload_to="brands/",
        blank=True,
        null=True,
        verbose_name="لوگو"
    )

    description = models.TextField(
        blank=True,
        null=True,
        verbose_name="توضیحات"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "برند"
        verbose_name_plural = "برندها"
        ordering = ["name"]

    def __str__(self):
        return self.name
    
    
    
class Attribute(models.Model):
    
    TEXT = "text"
    INTEGER = "integer"
    DECIMAL = "decimal"
    BOOLEAN = "boolean"
    SELECT = "select"

    ATTRIBUTE_TYPES = [
        (TEXT, "متنی"),
        (INTEGER, "عدد صحیح"),
        (DECIMAL, "عدد اعشاری"),
        (BOOLEAN, "بله/خیر"),
        (SELECT, "انتخابی"),
    ]

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="attributes",
        verbose_name="دسته‌بندی"
    )

    name = models.CharField(
        max_length=100,
        verbose_name="نام ویژگی"
    )

    slug = models.SlugField(
        max_length=120,
        verbose_name="اسلاگ"
    )

    attribute_type = models.CharField(
        max_length=20,
        choices=ATTRIBUTE_TYPES,
        verbose_name="نوع ویژگی"
    )

    is_required = models.BooleanField(
        default=False,
        verbose_name="اجباری"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال"
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name="ترتیب نمایش"
    )

    class Meta:
        verbose_name = "ویژگی"
        verbose_name_plural = "ویژگی‌ها"
        ordering = ["sort_order", "id"]

        constraints = [
            models.UniqueConstraint(
                fields=["category", "slug"],
                name="unique_attribute_slug_per_category"
            )
        ]

    def __str__(self):
        return f"{self.category.name} - {self.name}"


class AttributeOption(models.Model):

    attribute = models.ForeignKey(
        Attribute,
        on_delete=models.CASCADE,
        related_name="options",
        verbose_name="ویژگی"
    )

    value = models.CharField(
        max_length=100,
        verbose_name="مقدار"
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name="ترتیب نمایش"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال"
    )

    class Meta:
        verbose_name = "گزینه ویژگی"
        verbose_name_plural = "گزینه‌های ویژگی"
        ordering = ["sort_order", "id"]

        constraints = [
            models.UniqueConstraint(
                fields=["attribute", "value"],
                name="unique_option_per_attribute"
            )
        ]

    def __str__(self):
        return self.value
    
    
    
class Product(models.Model):
    barcode = models.CharField(max_length=32, unique=True, default=generate_barcode, editable=False, verbose_name='بارکد خودکار')
    
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="دسته‌بندی"
    )

    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="برند",
        null=True,
        blank=True
    )

    name = models.CharField(
        max_length=200,
        verbose_name="نام محصول"
    )

    model = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name="مدل"
    )

    slug = models.SlugField(
        max_length=250,
        unique=True,
        allow_unicode=True,
        verbose_name="اسلاگ"
    )

    sku = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="کد محصول"
    )

    short_description = models.TextField(
        blank=True,
        null=True,
        verbose_name="توضیح کوتاه"
    )

    description = models.TextField(
        blank=True,
        null=True,
        verbose_name="توضیحات"
    )

    price = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        verbose_name="قیمت"
    )

    old_price = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        blank=True,
        null=True,
        verbose_name="قیمت قبلی"
    )

    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="موجودی"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name
    
    
    
class ProductAttributeValue(models.Model):
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="attribute_values",
        verbose_name="محصول"
    )

    attribute = models.ForeignKey(
        Attribute,
        on_delete=models.PROTECT,
        related_name="product_values",
        verbose_name="ویژگی"
    )

    value = models.TextField(
        verbose_name="مقدار"
    )

    class Meta:
        verbose_name = "مقدار ویژگی محصول"
        verbose_name_plural = "مقادیر ویژگی محصولات"

        constraints = [
            models.UniqueConstraint(
                fields=["product", "attribute"],
                name="unique_attribute_per_product"
            )
        ]

    def __str__(self):
        return f"{self.product.name} - {self.attribute.name}"
    
    
    
class ProductImage(models.Model):
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(
        upload_to="products/"
    )

    alt = models.CharField(
        max_length=255,
        blank=True
    )

    is_primary = models.BooleanField(
        default=False
    )

    sort_order = models.PositiveIntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = [
            "sort_order",
            "id"
        ]

    def __str__(self):
        return f"{self.product.name} - {self.id}"
    
    def save(self, *args, **kwargs):
        
        if self.is_primary:

            ProductImage.objects.filter(
                product=self.product,
                is_primary=True
            ).exclude(
                pk=self.pk
            ).update(
                is_primary=False
            )

        super().save(
            *args,
            **kwargs
        )
        
        
