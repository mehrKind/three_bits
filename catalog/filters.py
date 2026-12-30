"""Validated product filters shared by listing and search requests."""
import re
from decimal import Decimal, InvalidOperation
from django.db.models import Case, F, FloatField, Q, Value, When
from django.db.models.functions import Cast
from rest_framework.exceptions import ValidationError
from .models import Category


def _ids(params, plural, singular):
    raw = params.get(plural, params.get(singular, ""))
    if not raw:
        return []
    parts = raw.split(",")
    if len(parts) > 100 or any(not re.fullmatch(r"[0-9]{1,10}", value.strip()) for value in parts):
        raise ValidationError({plural: "شناسه‌های فیلتر معتبر نیستند."})
    values = list({int(value) for value in parts})
    if any(value < 1 or value > 2147483647 for value in values):
        raise ValidationError({plural: "شناسه‌های فیلتر معتبر نیستند."})
    return values


def _price(params, name):
    value = params.get(name)
    if value in (None, ""):
        return None
    try:
        price = Decimal(value)
        if not price.is_finite() or price < 0 or price > Decimal("999999999999999"):
            raise InvalidOperation
        return price
    except (InvalidOperation, ValueError):
        raise ValidationError({name: "قیمت واردشده معتبر نیست."})


def _flag(params, name, alias=None):
    value = params.get(name, params.get(alias, "false") if alias else "false").lower()
    if value not in {"true", "false", "1", "0", ""}:
        raise ValidationError({name: "مقدار فیلتر معتبر نیست."})
    return value in {"true", "1"}


def filter_products(products, params):
    search = params.get("search", "").strip()
    if search:
        products = products.filter(Q(name__icontains=search) | Q(model__icontains=search)
            | Q(sku__icontains=search) | Q(short_description__icontains=search))
    categories = _ids(params, "categories", "category")
    if categories:
        rows = list(Category.objects.filter(is_active=True).values_list("id", "parent_id"))
        active = {pk for pk, _ in rows}
        selected = set(categories) & active
        while True:
            expanded = selected | {pk for pk, parent in rows if parent in selected}
            if expanded == selected:
                break
            selected = expanded
        products = products.filter(category_id__in=selected)
    brands = _ids(params, "brands", "brand")
    if brands:
        products = products.filter(brand_id__in=brands)
    minimum, maximum = _price(params, "min_price"), _price(params, "max_price")
    if minimum is not None and maximum is not None and minimum > maximum:
        raise ValidationError({"max_price": "حداکثر قیمت باید از حداقل قیمت بیشتر یا با آن برابر باشد."})
    if minimum is not None:
        products = products.filter(price__gte=minimum)
    if maximum is not None:
        products = products.filter(price__lte=maximum)
    if _flag(params, "in_stock", "available"):
        products = products.filter(stock__gt=0)
    if _flag(params, "discounted") or _flag(params, "amazing"):
        products = products.filter(old_price__gt=F("price"))
    for name, value in params.items():
        if name.startswith("attribute_") and value:
            attribute_id = name.removeprefix("attribute_")
            if not attribute_id.isascii() or not attribute_id.isdigit() or len(attribute_id) > 10:
                raise ValidationError({name: "شناسه ویژگی معتبر نیست."})
            products = products.filter(attribute_values__attribute_id=int(attribute_id),
                attribute_values__attribute__is_active=True, attribute_values__value=value)
    ordering = params.get("ordering", "-created_at")
    if ordering in {"discount", "-discount"}:
        products = products.annotate(discount_percent=Case(
            When(old_price__gt=F("price"), then=(F("old_price")-F("price"))*Value(100.0)/Cast(F("old_price"), FloatField())),
            default=Value(0.0), output_field=FloatField()))
        return products.order_by("-discount_percent", "-pk").distinct()
    if ordering not in {"price", "-price", "name", "-name", "created_at", "-created_at", "id", "-id"}:
        ordering = "-created_at"
    tie_breaker = "-pk" if ordering.startswith("-") else "pk"
    return products.order_by(ordering, tie_breaker).distinct()
