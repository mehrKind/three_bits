from django.urls import path

from .views import (
    PaymentCreateView,
    PaymentListView,
    PaymentDetailView,
    MockPaymentView,
    MockPaymentSuccessView,
    MockPaymentFailedView,
    PaymentRefundView,
)

urlpatterns = [

    path(
        "<int:pk>/refund/",
        PaymentRefundView.as_view(),
        name="payment-refund"
    ),

    path(
        "",
        PaymentListView.as_view(),
        name="payment-list"
    ),

    path(
        "<int:pk>/",
        PaymentDetailView.as_view(),
        name="payment-detail"
    ),



]