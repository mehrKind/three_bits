from django.urls import path
from .views import LoginView, StateView, ProductView, SaleView, LabelView

urlpatterns = [
    path('labels/<int:pk>/', LabelView.as_view()),
    path('login/', LoginView.as_view()),
    path('state/', StateView.as_view()),
    path('products/', ProductView.as_view()),
    path('sales/', SaleView.as_view()),
]
