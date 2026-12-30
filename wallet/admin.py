
from django.contrib import admin

from .models import Wallet, WalletTransaction


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "user",
        "balance",
        "created_at",
        "updated_at",
    ]

    search_fields = ["user__mobile"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "wallet",
        "transaction_type",
        "source",
        "amount",
        "status",
        "order",
        "created_at",
    ]

    list_filter = [
        "transaction_type",
        "source",
        "status",
        "created_at",
    ]

    search_fields = [
        "wallet__user__mobile",
        "reference_id",
        "description",
    ]

    readonly_fields = [
        "wallet",
        "order",
        "transaction_type",
        "source",
        "status",
        "amount",
        "balance_after",
        "description",
        "reference_id",
        "created_at",
    ]