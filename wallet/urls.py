from django.urls import path

from .views import (
    WalletDetailView,
    WalletTransactionListView,
    WalletTopUpView,
)


urlpatterns = [
    path(
        "",
        WalletDetailView.as_view(),
        name="wallet-detail",
    ),

    path(
        "transactions/",
        WalletTransactionListView.as_view(),
        name="wallet-transactions",
    ),

]
