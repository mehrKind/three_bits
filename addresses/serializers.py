from rest_framework import serializers

from .models import Address


class AddressSerializer(serializers.ModelSerializer):

    class Meta:
        model = Address

        fields = [
            "id",
            "title",
            "receiver_name",
            "phone",
            "province",
            "city",
            "address",
            "postal_code",
            "is_default",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_phone(self, value):

        if not value.isdigit():
            raise serializers.ValidationError(
                "شماره موبایل باید فقط شامل اعداد باشد."
            )

        if len(value) != 11 or not value.startswith("09"):
            raise serializers.ValidationError(
                "شماره موبایل معتبر نیست."
            )

        return value

    def validate_postal_code(self, value):
        if not value:
            return value

        if not value.isdigit():
            raise serializers.ValidationError(
                "کد پستی باید فقط شامل اعداد باشد."
            )

        if len(value) != 10:
            raise serializers.ValidationError(
                "کد پستی باید ۱۰ رقم باشد."
            )

        return value

    def create(self, validated_data):

        user = self.context["request"].user

        is_default = validated_data.get(
            "is_default",
            False
        )

        # اگر اولین آدرس کاربر باشد،
        # خودکار پیش‌فرض شود.
        if not Address.objects.filter(
            user=user
        ).exists():

            is_default = True

        # اگر این آدرس قرار است پیش‌فرض باشد،
        # بقیه را از حالت پیش‌فرض خارج کن.
        if is_default:

            Address.objects.filter(
                user=user,
                is_default=True
            ).update(
                is_default=False
            )

        validated_data["user"] = user
        validated_data["is_default"] = is_default

        return Address.objects.create(
            **validated_data
        )

    def update(self, instance, validated_data):

        is_default = validated_data.get(
            "is_default",
            instance.is_default
        )

        if is_default:

            Address.objects.filter(
                user=instance.user,
                is_default=True
            ).exclude(
                id=instance.id
            ).update(
                is_default=False
            )

        instance.is_default = is_default

        for attr, value in validated_data.items():

            if attr != "is_default":
                setattr(
                    instance,
                    attr,
                    value
                )

        instance.save()

        return instance