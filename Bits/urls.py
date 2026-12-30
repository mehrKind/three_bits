from django.contrib import admin
from django.urls import path
from django.contrib import admin
from django.urls import path, include
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

API_VERSION = "v1"
urlpatterns = [
    path('api/v1/desktop/', include('desktop.urls')),
    path('admin/', admin.site.urls),
    path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path(f'api/{API_VERSION}/accounts/', include("accounts.urls")),
    path(f'api/{API_VERSION}/addresses/', include("addresses.urls")),
    path(f'api/{API_VERSION}/catalog/', include("catalog.urls")),
    path(f'api/{API_VERSION}/cart/', include("cart.urls")),
    path(f'api/{API_VERSION}/orders/', include("orders.urls")),
    path(f'api/{API_VERSION}/wallet/', include("wallet.urls")),
    path(f'api/{API_VERSION}/payments/', include("payments.urls")),
]


# media and static files
urlpatterns += staticfiles_urlpatterns()

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
