from django.urls import path

from .views import (
    OrderListCreateView,
    OrderDetailView,
    OrderCancelView,
    OrderPayWithWalletView,
)


urlpatterns = [
    path(
        "",
        OrderListCreateView.as_view(),
        name="order-list-create"
    ),

    path(
        "<int:pk>/",
        OrderDetailView.as_view(),
        name="order-detail"
    ),

    path(
        "<int:pk>/cancel/",
        OrderCancelView.as_view(),
        name="order-cancel"
    ),

    path(
        "<int:pk>/pay-wallet/",
        OrderPayWithWalletView.as_view(),
        name="order-pay-wallet"
    ),
]