from rest_framework import serializers
from django.db import transaction
from .models import (
    Category,
    Brand,
    Attribute,
    AttributeOption,
    ProductAttributeValue, Product, ProductImage
)

class AttributeOptionSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = AttributeOption

        fields = [
            "id",
            "value",
            "sort_order",
            "is_active",
        ]

        read_only_fields = [
            "id",
        ]


class AttributeSerializer(serializers.ModelSerializer):

    options = AttributeOptionSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Attribute

        fields = [
            "id",
            "name",
            "slug",
            "attribute_type",
            "is_required",
            "is_active",
            "sort_order",
            "options",
        ]

        read_only_fields = [
            "id",
            "options",
        ]


class ProductAttributeValueSerializer(
    serializers.ModelSerializer
):

    attribute_name = serializers.CharField(
        source="attribute.name",
        read_only=True
    )

    attribute_type = serializers.CharField(
        source="attribute.attribute_type",
        read_only=True
    )

    class Meta:

        model = ProductAttributeValue

        fields = [
            "id",
            "attribute",
            "attribute_name",
            "attribute_type",
            "value",
        ]

        read_only_fields = [
            "id",
            "attribute_name",
            "attribute_type",
        ]

    def validate_attribute(self, attribute):

        if not attribute.is_active:

            raise serializers.ValidationError(
                "این ویژگی فعال نیست."
            )

        return attribute
        

# serializer for product image
class ProductImageSerializer(
    serializers.ModelSerializer
):

    class Meta:

        model = ProductImage

        fields = [
            "id",
            "image",
            "alt",
            "is_primary",
            "sort_order",
        ]

        read_only_fields = [
            "id"
        ]
        

class ProductSerializer(
    serializers.ModelSerializer
):

    attribute_values = (
        ProductAttributeValueSerializer(
            many=True
        )
    )

    category_name = serializers.CharField(
        source="category.name",
        read_only=True
    )

    brand_name = serializers.CharField(
        source="brand.name",
        read_only=True
    )
    
    images = ProductImageSerializer(
        many=True,
        read_only=True
    )

    class Meta:

        model = Product

        fields = [
            "id",

            "category",
            "category_name",

            "brand",
            "brand_name",

            "name",
            "model",
            "slug",
            "sku",

            "short_description",
            "description",

            "price",
            "old_price",
            "stock",
            "is_active",

            "attribute_values",
            
            "images",

            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "category_name",
            "brand_name",
            "created_at",
            "updated_at",
        ]

    # ==========================================
    # Validate
    # ==========================================

    def validate(self, attrs):

        category = attrs.get(
            "category"
        )

        attribute_values = attrs.get(
            "attribute_values",
            []
        )

        # اگر category در درخواست نبود
        # در Update ممکن است category در attrs نباشد
        if not category:

            if self.instance:

                category = self.instance.category

            else:

                return attrs

        # --------------------------------------
        # ویژگی‌هایی که کاربر ارسال کرده
        # --------------------------------------

        provided_attributes = {
            item["attribute"].id
            for item in attribute_values
        }

        # --------------------------------------
        # ویژگی‌های اجباری Category
        # --------------------------------------

        required_attributes = set(
            Attribute.objects.filter(
                category=category,
                is_required=True,
                is_active=True
            ).values_list(
                "id",
                flat=True
            )
        )

        # --------------------------------------
        # بررسی ویژگی‌های اجباری
        # --------------------------------------

        missing_attributes = (
            required_attributes
            - provided_attributes
        )

        if missing_attributes:

            names = (
                Attribute.objects
                .filter(
                    id__in=missing_attributes
                )
                .values_list(
                    "name",
                    flat=True
                )
            )

            raise serializers.ValidationError(
                {
                    "attribute_values": (
                        "ویژگی‌های اجباری وارد نشده‌اند: "
                        + ", ".join(names)
                    )
                }
            )

        return attrs

    # ==========================================
    # Validate Attribute Values
    # ==========================================

    def validate_attribute_values(
        self,
        attribute_values
    ):

        # ابتدا Category را از داده‌های ارسالی بگیر
        category_id = self.initial_data.get(
            "category"
        )

        # در Update ممکن است category ارسال نشده باشد
        if not category_id and self.instance:

            category_id = (
                self.instance.category_id
            )

        if not category_id:

            return attribute_values

        # --------------------------------------
        # ویژگی‌های مجاز این Category
        # --------------------------------------

        valid_attributes = set(
            Attribute.objects.filter(
                category_id=category_id,
                is_active=True
            ).values_list(
                "id",
                flat=True
            )
        )

        # --------------------------------------
        # بررسی تک تک ویژگی‌ها
        # --------------------------------------

        for item in attribute_values:

            attribute = item["attribute"]

            if attribute.id not in valid_attributes:

                raise serializers.ValidationError(
                    f"ویژگی «{attribute.name}» "
                    f"متعلق به این دسته‌بندی نیست."
                )

        return attribute_values

    # ==========================================
    # Create
    # ==========================================

    @transaction.atomic
    def create(
        self,
        validated_data
    ):

        attribute_values = (
            validated_data.pop(
                "attribute_values",
                []
            )
        )

        # --------------------------------------
        # ساخت محصول
        # --------------------------------------

        product = Product.objects.create(
            **validated_data
        )

        # --------------------------------------
        # ساخت ویژگی‌های محصول
        # --------------------------------------

        for item in attribute_values:

            ProductAttributeValue.objects.create(
                product=product,
                **item
            )

        return product

    # ==========================================
    # Update
    # ==========================================

    @transaction.atomic
    def update(
        self,
        instance,
        validated_data
    ):

        attribute_values = (
            validated_data.pop(
                "attribute_values",
                None
            )
        )

        # --------------------------------------
        # Update اطلاعات اصلی Product
        # --------------------------------------

        for attr, value in validated_data.items():

            setattr(
                instance,
                attr,
                value
            )

        instance.save()

        # --------------------------------------
        # Update ویژگی‌ها
        # --------------------------------------

        if attribute_values is not None:

            instance.attribute_values.all().delete()

            for item in attribute_values:

                ProductAttributeValue.objects.create(
                    product=instance,
                    **item
                )

        return instance
    
class CategoryAttributeOptionSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = AttributeOption

        fields = [
            "id",
            "value",
        ]

        read_only_fields = [
            "id",
        ]


class CategoryAttributeSerializer(
    serializers.ModelSerializer
):

    options = CategoryAttributeOptionSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Attribute

        fields = [
            "id",
            "name",
            "attribute_type",
            "is_required",
            "is_active",
            "sort_order",
            "options",
        ]

        read_only_fields = [
            "id",
        ]


class CategorySerializer(
    serializers.ModelSerializer
):

    attributes = CategoryAttributeSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Category

        fields = [
            "id",
            "name",
            "slug",
            "is_active",
            "attributes",
        ]

        read_only_fields = [
            "id",
        ]
        
        
class CategoryListSerializer(serializers.ModelSerializer):
    parent_id = serializers.IntegerField(read_only=True)
    parent_name = serializers.CharField(
        source="parent.name",
        read_only=True
    )

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "parent",
            "parent_id",
            "parent_name",
            "image",
            "is_active",
        ]


class BrandListSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Brand

        fields = [
            "id",
            "name",
            "slug",
            "logo",
            "is_active",
        ]

        read_only_fields = [
            "id",
        ]


class BrandSerializer(serializers.ModelSerializer):

    class Meta:
        model = Brand

        fields = [
            "id",
            "name",
            "slug",
            "logo",
            "is_active",
        ]

        read_only_fields = [
            "id",
        ]