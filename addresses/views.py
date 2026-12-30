from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Address
from .serializers import AddressSerializer


class AddressListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        addresses = Address.objects.filter(
            user=request.user
        )

        serializer = AddressSerializer(
            addresses,
            many=True
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )

    def post(self, request):

        serializer = AddressSerializer(
            data=request.data,
            context={
                "request": request
            }
        )

        serializer.is_valid(
            raise_exception=True
        )

        address = serializer.save()

        return Response(
            {
                "status": True,
                "message": "آدرس با موفقیت اضافه شد.",
                "data": AddressSerializer(
                    address
                ).data
            },
            status=status.HTTP_201_CREATED
        )


class AddressDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):

        return Address.objects.filter(
            id=pk,
            user=request.user
        ).first()

    def get(self, request, pk):

        address = self.get_object(
            request,
            pk
        )

        if not address:
            return Response(
                {
                    "status": False,
                    "message": "آدرس پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = AddressSerializer(
            address
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            }
        )

    def patch(self, request, pk):

        address = self.get_object(
            request,
            pk
        )

        if not address:
            return Response(
                {
                    "status": False,
                    "message": "آدرس پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = AddressSerializer(
            address,
            data=request.data,
            partial=True,
            context={
                "request": request
            }
        )

        serializer.is_valid(
            raise_exception=True
        )

        address = serializer.save()

        return Response(
            {
                "status": True,
                "message": "آدرس با موفقیت بروزرسانی شد.",
                "data": AddressSerializer(
                    address
                ).data
            }
        )

    def delete(self, request, pk):
        
        address = self.get_object(
            request,
            pk
        )

        if not address:
            return Response(
                {
                    "status": False,
                    "message": "آدرس پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        was_default = address.is_default

        address.delete()

        # اگر آدرس حذف‌شده پیش‌فرض بوده،
        # یکی از آدرس‌های باقی‌مانده را پیش‌فرض کن.
        if was_default:

            next_address = Address.objects.filter(
                user=request.user
            ).order_by(
                "-created_at"
            ).first()

            if next_address:
                next_address.is_default = True
                next_address.save(
                    update_fields=[
                        "is_default",
                        "updated_at"
                    ]
                )

        return Response(
            {
                "status": True,
                "message": "آدرس با موفقیت حذف شد."
            },
            status=status.HTTP_200_OK
        )
        
        
class SetDefaultAddressView(APIView):
    
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):

        address = Address.objects.filter(
            id=pk,
            user=request.user
        ).first()

        if not address:
            return Response(
                {
                    "status": False,
                    "message": "آدرس پیدا نشد."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # همه آدرس‌های کاربر را از حالت پیش‌فرض خارج می‌کنیم
        Address.objects.filter(
            user=request.user,
            is_default=True
        ).exclude(
            id=address.id
        ).update(
            is_default=False
        )

        # این آدرس را پیش‌فرض می‌کنیم
        address.is_default = True
        address.save(
            update_fields=["is_default", "updated_at"]
        )

        return Response(
            {
                "status": True,
                "message": "آدرس پیش‌فرض با موفقیت تغییر کرد.",
                "data": AddressSerializer(
                    address
                ).data
            },
            status=status.HTTP_200_OK
        )