from django import forms

from .models import (
    Product,
    Attribute,
    ProductAttributeValue,
)


class ProductAdminForm(forms.ModelForm):
    original_stock = forms.IntegerField(required=False, widget=forms.HiddenInput)

    def clean(self):
        data = super().clean()
        if self.instance.pk:
            current = Product.objects.select_for_update().get(pk=self.instance.pk)
            if data.get('original_stock') != current.stock:
                self.add_error('stock', 'موجودی در فاصله ویرایش تغییر کرده است. صفحه را تازه کنید و دوباره بررسی کنید.')
        return data


    class Meta:
        model = Product
        fields = [
            "category",
            "brand",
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
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial['original_stock'] = self.instance.stock

        category_id = (
            self.data.get("category")                      # POST
            or getattr(self, "request_category_id", None)  # GET از ادمین
            or self.initial.get("category")                # add با ?category=
            or (self.instance.category_id if self.instance.pk else None)
        )

        if not category_id:
            return

        attributes = (
            Attribute.objects
            .filter(
                category_id=category_id,
                is_active=True
            )
            .prefetch_related("options")
            .order_by("sort_order", "id")
        )

        for attribute in attributes:

            field_name = f"attribute_{attribute.id}"

            # مقدار قبلی محصول
            initial_value = ""

            if self.instance and self.instance.pk:

                old_value = (
                    ProductAttributeValue.objects
                    .filter(
                        product=self.instance,
                        attribute=attribute
                    )
                    .first()
                )

                if old_value:
                    initial_value = old_value.value

            # -------------------------
            # SELECT
            # -------------------------

            if attribute.attribute_type == "select":

                choices = [
                    ("", "---------")
                ]

                choices += [
                    (
                        option.value,
                        option.value
                    )
                    for option in attribute.options.filter(
                        is_active=True
                    )
                ]

                self.fields[field_name] = forms.ChoiceField(
                    label=attribute.name,
                    required=attribute.is_required,
                    choices=choices,
                    initial=initial_value,
                )

            # -------------------------
            # BOOLEAN
            # -------------------------

            elif attribute.attribute_type == "boolean":

                self.fields[field_name] = forms.BooleanField(
                    label=attribute.name,
                    required=False,
                    initial=initial_value == "true",
                )

            # -------------------------
            # INTEGER
            # -------------------------

            elif attribute.attribute_type == "integer":

                self.fields[field_name] = forms.IntegerField(
                    label=attribute.name,
                    required=attribute.is_required,
                    initial=initial_value,
                )

            # -------------------------
            # DECIMAL
            # -------------------------

            elif attribute.attribute_type == "decimal":

                self.fields[field_name] = forms.DecimalField(
                    label=attribute.name,
                    required=attribute.is_required,
                    initial=initial_value,
                )

            # -------------------------
            # TEXT
            # -------------------------

            else:

                self.fields[field_name] = forms.CharField(
                    label=attribute.name,
                    required=attribute.is_required,
                    initial=initial_value,
                )