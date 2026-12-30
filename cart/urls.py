from django.urls import path
from .views import (
    CartView,
    CartAddView,
    CartItemUpdateView,
    CartItemDeleteView,
    CartClearView
)

urlpatterns = [

    path(
        "",
        CartView.as_view(),
        name="cart"
    ),

    path(
        "add/",
        CartAddView.as_view(),
        name="cart-add"
    ),

    path(
        "items/<int:pk>/",
        CartItemUpdateView.as_view(),
        name="cart-item-update"
    ),

    path(
        "items/<int:pk>/delete/",
        CartItemDeleteView.as_view(),
        name="cart-item-delete"
    ),

    path(
        "clear/",
        CartClearView.as_view(),
        name="cart-clear"
    ),

]