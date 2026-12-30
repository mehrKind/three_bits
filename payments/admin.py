from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "order",
        "user",
        "amount",
        "gateway",
        "status",
        "authority",
        "reference_id",
        "created_at",
    ]

    list_filter = [
        "gateway",
        "status",
        "created_at",
    ]

    search_fields = [
        "order__id",
        "user__mobile",
        "authority",
        "reference_id",
    ]

    readonly_fields = [
        "created_at",
        "updated_at",
    ]