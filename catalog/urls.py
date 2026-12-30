from django.urls import path

from .views import (
    CatalogRevisionView,
    CategoryListView,
    CategoryDetailView,
    CategoryAttributesView,
    BrandListView,
    BrandDetailView,
    ProductListView,
    ProductDetailView,
)

urlpatterns = [
    path("revision/", CatalogRevisionView.as_view()),

    path(
        "categories/",
        CategoryListView.as_view(),
        name="category-list"
    ),

    path(
        "categories/<int:pk>/",
        CategoryDetailView.as_view(),
        name="category-detail"
    ),

    path(
        "categories/<int:category_id>/attributes/",
        CategoryAttributesView.as_view(),
        name="category-attributes"
    ),

    path(
        "brands/",
        BrandListView.as_view(),
        name="brand-list"
    ),

    path(
        "brands/<int:pk>/",
        BrandDetailView.as_view(),
        name="brand-detail"
    ),
    path(
        "products/",
        ProductListView.as_view(),
        name="product-list"
    ),

    path(
        "products/<int:pk>/",
        ProductDetailView.as_view(),
        name="product-detail"
    ),
    
]
