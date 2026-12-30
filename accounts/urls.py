from django.urls import path

from .views import (
    SendOTPView,
    VerifyOTPView,
    CompleteRegistrationView,
    MeView,
    ChangePasswordView,
    LogoutView
)
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),

    path(
        "send-otp/",
        SendOTPView.as_view(),
        name="send-otp"
    ),

    path(
        "verify-otp/",
        VerifyOTPView.as_view(),
        name="verify-otp"
    ),

    path(
        "complete-registration/",
        CompleteRegistrationView.as_view(),
        name="complete-registration"
    ),

    path(
        "me/",
        MeView.as_view(),
        name="me"
    ),
    path(
        "logout/",
        LogoutView.as_view(),
        name="logout"
    ),

]