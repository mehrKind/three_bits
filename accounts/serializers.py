import re
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework import serializers
from .models import User

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

def normalize_phone(value: str) -> str:
    value = value.translate(_DIGITS)
    value = re.sub(r"[\s\-]", "", value)
    if value.startswith("+98"):
        value = "0" + value[3:]
    elif value.startswith("0098"):
        value = "0" + value[4:]
    elif value.startswith("98") and len(value) == 12:
        value = "0" + value[2:]
    return value


class PhoneField(serializers.CharField):
    def to_internal_value(self, data):
        value = normalize_phone(super().to_internal_value(data))
        if not re.fullmatch(r"09\d{9}", value):
            raise serializers.ValidationError("شماره موبایل معتبر نیست.")
        return value

class SendOTPSerializer(serializers.Serializer):
    phone = PhoneField()


class VerifyOTPSerializer(serializers.Serializer):
    phone = PhoneField()
    code = serializers.CharField(min_length=6, max_length=6)

    def validate_code(self, value):
        value = value.translate(_DIGITS)
        if not value.isdigit():
            raise serializers.ValidationError("کد تایید باید عددی باشد.")
        return value


class CompleteRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "password"]

    def validate_first_name(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("نام حداقل ۲ حرف باشد.")
        return value

    def validate_last_name(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("نام خانوادگی حداقل ۲ حرف باشد.")
        return value

    def validate_password(self, value):
        if not re.search(r"[a-z]", value):
            raise serializers.ValidationError("حداقل یک حرف کوچک لازم است.")
        if not re.search(r"[A-Z]", value):
            raise serializers.ValidationError("حداقل یک حرف بزرگ لازم است.")
        return value

    def update(self, instance, validated_data):
        instance.first_name = validated_data["first_name"]
        instance.last_name = validated_data["last_name"]
        instance.set_password(validated_data["password"])
        instance.is_profile_completed = True   # قبلاً هیچ‌جا True نمی‌شد
        instance.save()
        return instance


class UserSerializer(serializers.ModelSerializer):
    has_password = serializers.SerializerMethodField()

    def get_has_password(self, obj):
        return obj.has_usable_password()


    class Meta:
        model = User

        fields = [
            "id",
            "phone",
            "email",
            "first_name",
            "last_name",
            "avatar",
            "birth_date",
            "national_code",
            "notification_settings",
            "has_password",
            "is_profile_completed",
            "date_joined",
        ]

        read_only_fields = [
            "id",
            "phone",
            "date_joined",
        ]


class UpdateProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)

    def validate_email(self, value):
        value = value.strip().lower() if value else None
        if value and User.objects.filter(email__iexact=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("این ایمیل قبلاً استفاده شده است.")
        return value

    def validate_first_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("نام حداقل ۲ حرف باشد.")
        return value.strip()

    def validate_last_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("نام خانوادگی حداقل ۲ حرف باشد.")
        return value.strip()

    def validate_birth_date(self, value):
        if value and value > timezone.localdate():
            raise serializers.ValidationError("تاریخ تولد نمی‌تواند در آینده باشد.")
        return value

    def validate_national_code(self, value):
        value = value.translate(_DIGITS).strip()
        if not value:
            return value
        if not re.fullmatch(r"[0-9]{10}", value) or len(set(value)) == 1:
            raise serializers.ValidationError("کد ملی معتبر نیست.")
        remainder = sum(int(value[i]) * (10-i) for i in range(9)) % 11
        if int(value[-1]) != (remainder if remainder < 2 else 11-remainder):
            raise serializers.ValidationError("کد ملی معتبر نیست.")
        return value

    def validate_avatar(self, value):
        if value:
            if value.size > 2 * 1024 * 1024:
                raise serializers.ValidationError("حجم تصویر نباید بیشتر از ۲ مگابایت باشد.")
            if value.image.format not in {"JPEG", "PNG", "WEBP"}:
                raise serializers.ValidationError("فرمت تصویر باید JPG، PNG یا WebP باشد.")
        return value

    def validate_notification_settings(self, value):
        allowed = {
            "email": {"orderUpdates", "promotions", "newsletter"},
            "sms": {"orderUpdates", "promotions"},
            "push": {"orderUpdates", "promotions", "chats"},
        }
        if not isinstance(value, dict) or set(value) != set(allowed):
            raise serializers.ValidationError("تنظیمات اعلان‌ها معتبر نیست.")
        for channel, keys in allowed.items():
            options = value[channel]
            if not isinstance(options, dict) or set(options) != keys or any(type(v) is not bool for v in options.values()):
                raise serializers.ValidationError("تنظیمات اعلان‌ها معتبر نیست.")
        return value


    class Meta:
        model = User

        fields = [
            "first_name",
            "last_name",
            "email",
            "avatar",
            "birth_date",
            "national_code",
            "notification_settings",
        ]

class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(required=False, allow_blank=True, write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        user = self.context["request"].user
        if user.has_usable_password() and not user.check_password(attrs.get("current_password", "")):
            raise serializers.ValidationError({"current_password": "رمز عبور فعلی صحیح نیست."})
        try:
            validate_password(attrs["new_password"], user=user)
        except ValidationError as exc:
            raise serializers.ValidationError({"new_password": exc.messages})
        return attrs
