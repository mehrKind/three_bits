from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from .models import Category, Brand, Attribute, Product
from .serializers import (
    CategorySerializer,
    BrandSerializer,
    AttributeSerializer,
    ProductSerializer, CategoryListSerializer,
    BrandListSerializer
)

from .pagination import ProductPagination
from .filters import filter_products


class CategoryAttributesView(APIView):
    
    permission_classes = [AllowAny]

    def get(self, request, category_id):

        category = Category.objects.filter(
            id=category_id,
            is_active=True
        ).first()

        if not category:
            return Response(
                {
                    "status": False,
                    "message": "دسته‌بندی پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        attributes = Attribute.objects.filter(
            category=category,
            is_active=True
        )

        serializer = AttributeSerializer(
            attributes,
            many=True
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


# product list view
class ProductListView(APIView):

    permission_classes = [AllowAny]
    pagination_class = ProductPagination

    def get(self, request):
        from orders.services import OrderService
        OrderService.expire_due_orders()

        products = Product.objects.filter(
            is_active=True
        ).select_related(
            "category",
            "brand"
        ).prefetch_related(
            "attribute_values__attribute", "images"
        )

        products = filter_products(products, request.query_params)

        # ======================================
        # Pagination
        # ======================================

        paginator = self.pagination_class()

        page = paginator.paginate_queryset(
            products,
            request,
            view=self
        )

        serializer = ProductSerializer(
            page,
            many=True
        )

        return paginator.get_paginated_response(
            {
                "data": serializer.data
            }
        )
        
        
class ProductDetailView(APIView):
    
    permission_classes = [AllowAny]

    def get(self, request, pk):
        from orders.services import OrderService
        OrderService.expire_due_orders(product_ids=[pk])

        product = Product.objects.filter(
            id=pk,
            is_active=True
        ).select_related(
            "category",
            "brand"
        ).first()

        if not product:

            return Response(
                {
                    "status": False,
                    "message": "محصول پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductSerializer(
            product
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            }
        )
        
        
class CategoryListView(APIView):
    
    permission_classes = [
        AllowAny
    ]

    def get(self, request):

        categories = (
            Category.objects
            .filter(
                is_active=True
            )
            .order_by("name")
        )

        serializer = CategoryListSerializer(
            categories,
            many=True
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )
        

class CategoryDetailView(APIView):
    
    permission_classes = [
        AllowAny
    ]

    def get(self, request, pk):

        category = (
            Category.objects
            .filter(
                id=pk,
                is_active=True
            )
            .prefetch_related(
                "attributes__options"
            )
            .first()
        )

        if not category:

            return Response(
                {
                    "status": False,
                    "message": "دسته‌بندی پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = CategorySerializer(
            category
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        ) 
 
class BrandListView(APIView):
    
    permission_classes = [
        AllowAny
    ]

    def get(self, request):

        brands = (
            Brand.objects
            .filter(
                is_active=True
            )
            .order_by("name")
        )

        serializer = BrandListSerializer(
            brands,
            many=True
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )
        
        
class BrandDetailView(APIView):
    
    permission_classes = [
        AllowAny
    ]

    def get(self, request, pk):

        brand = (
            Brand.objects
            .filter(
                id=pk,
                is_active=True
            )
            .first()
        )

        if not brand:

            return Response(
                {
                    "status": False,
                    "message": "برند پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = BrandSerializer(
            brand
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )

class CatalogRevisionView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        from hashlib import sha256
        from orders.services import OrderService
        from .models import ProductImage, ProductAttributeValue
        OrderService.expire_due_orders()
        digest = sha256()
        for model in (Product, Category, Brand, ProductImage, ProductAttributeValue, Attribute):
            for row in model.objects.order_by('pk').values_list().iterator():
                digest.update(repr(row).encode())
        return Response({'revision': digest.hexdigest()}, headers={'Cache-Control': 'no-store'})
