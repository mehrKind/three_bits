from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .serializers import (
    SendOTPSerializer,
    VerifyOTPSerializer,
    UserSerializer,
    UpdateProfileSerializer,
    CompleteRegistrationSerializer
)
from .otp import send_otp, verify_otp, OTPError
from rest_framework.throttling import ScopedRateThrottle


class SendOTPView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "otp_send"

    def post(self, request):
        serializer = SendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            send_otp(serializer.validated_data["phone"])
        except OTPError as e:
            return Response(
                {"status": False, "message": e.message},
                status=e.status_code,
            )

        return Response({"status": True, "message": "کد تایید ارسال شد."})


class VerifyOTPView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "otp_verify"

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data["phone"]
        code = serializer.validated_data["code"]

        try:
            verify_otp(phone, code)
        except OTPError as e:
            return Response(
                {"status": False, "message": e.message},
                status=e.status_code,
            )

        user, created = User.objects.get_or_create(
            phone=phone,
            defaults={"is_active": True, "is_profile_completed": False},
        )

        if not user.is_active:
            return Response(
                {"status": False, "message": "حساب شما غیرفعال است."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if created:
            user.set_unusable_password()
            user.save(update_fields=["password"])

        refresh = RefreshToken.for_user(user)

        return Response({
            "status": True,
            "message": "شماره موبایل تایید شد." if created else "ورود با موفقیت انجام شد.",
            "data": {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
                "is_new_user": created,
                "profile_completed": user.is_profile_completed,
            },
        })

class MeView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = UserSerializer(
            request.user
        )

        return Response(
            {
                "status": True,
                "data": serializer.data
            }
        )

    def patch(self, request):

        serializer = UpdateProfileSerializer(
            request.user,
            data=request.data,
            partial=True
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            {
                "status": True,
                "message": "اطلاعات پروفایل با موفقیت بروزرسانی شد.",
                "data": UserSerializer(
                    request.user
                ).data
            }
        )
        
        
class CompleteRegistrationView(APIView):
    
    permission_classes = [IsAuthenticated]

    def post(self, request):

        user = request.user

        if user.is_profile_completed:
            return Response(
                {
                    "status": False,
                    "message": "پروفایل شما قبلاً تکمیل شده است."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = CompleteRegistrationSerializer(
            user,
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            {
                "status": True,
                "message": "ثبت نام با موفقیت انجام شد.",
                "data": {
                    "user": UserSerializer(
                        user
                    ).data,
                    "profile_completed": True
                }
            },
            status=status.HTTP_200_OK
        )
        
        
# logout view
class LogoutView(APIView):
    
    permission_classes = [IsAuthenticated]

    def post(self, request):

        refresh_token = request.data.get(
            "refresh"
        )

        if not refresh_token:
            return Response(
                {
                    "status": False,
                    "message": "Refresh token الزامی است."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            token = RefreshToken(
                refresh_token
            )

            token.blacklist()

            return Response(
                {
                    "status": True,
                    "message": "با موفقیت خارج شدید."
                },
                status=status.HTTP_200_OK
            )

        except Exception:

            return Response(
                {
                    "status": False,
                    "message": "Refresh token نامعتبر است."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .serializers import ChangePasswordSerializer
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        return Response({"status": True, "message": "رمز عبور با موفقیت ذخیره شد."})
