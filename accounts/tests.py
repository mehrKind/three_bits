import io
import tempfile
from datetime import timedelta
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase
from .models import User

class ProfileTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone="09123456789", password="Initial!Pass468")
        self.client.force_authenticate(self.user)
        self.url = "/api/v1/accounts/me/"
        self.password_url = "/api/v1/accounts/change-password/"

    def test_authentication_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.assertEqual(self.client.patch(self.url, {}).status_code, 401)
        self.assertEqual(self.client.post(self.password_url, {}).status_code, 401)

    def test_profile_persists_and_phone_is_immutable(self):
        response = self.client.patch(self.url, {"first_name": "Ali", "last_name": "Ahmadi", "email": "TEST@example.com", "birth_date": "1996-07-05", "phone": "09999999999"}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.user.refresh_from_db()
        self.assertEqual(self.user.phone, "09123456789")
        self.assertEqual(self.user.email, "test@example.com")
        self.assertEqual(self.client.get(self.url).data["data"]["birth_date"], "1996-07-05")

    def test_optional_fields_can_be_cleared(self):
        for email in ["", None]:
            response = self.client.patch(self.url, {"email": email, "birth_date": None, "national_code": ""}, format="json")
            self.assertEqual(response.status_code, 200, response.data)
        self.user.refresh_from_db()
        self.assertIsNone(self.user.email)

    def test_duplicate_email_is_validation_error(self):
        User.objects.create_user(phone="09111111111", email="other@example.com")
        self.assertEqual(self.client.patch(self.url, {"email": "OTHER@example.com"}, format="json").status_code, 400)

    def test_invalid_personal_data_rejected(self):
        response = self.client.patch(self.url, {"birth_date": str(timezone.localdate() + timedelta(days=1)), "national_code": "1111111111"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("birth_date", response.data)
        self.assertIn("national_code", response.data)

    def test_notifications_persist_and_validate_shape(self):
        settings = {"email": {"orderUpdates": True, "promotions": False, "newsletter": False}, "sms": {"orderUpdates": True, "promotions": False}, "push": {"orderUpdates": True, "promotions": False, "chats": True}}
        self.assertEqual(self.client.patch(self.url, {"notification_settings": settings}, format="json").status_code, 200)
        self.assertEqual(self.client.get(self.url).data["data"]["notification_settings"], settings)
        self.assertEqual(self.client.patch(self.url, {"notification_settings": {"sms": "yes"}}, format="json").status_code, 400)

    def test_password_change_requires_current_password(self):
        new = "New<p>&Pass!6492"
        self.assertEqual(self.client.post(self.password_url, {"current_password": "wrong", "new_password": new}).status_code, 400)
        self.assertEqual(self.client.post(self.password_url, {"current_password": "Initial!Pass468", "new_password": "123"}).status_code, 400)
        self.assertEqual(self.client.post(self.password_url, {"current_password": "Initial!Pass468", "new_password": new}).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new))
        self.assertFalse(self.user.check_password("Initial!Pass468"))

    def test_otp_only_user_can_set_first_password(self):
        self.user.set_unusable_password()
        self.user.save()
        self.assertFalse(self.client.get(self.url).data["data"]["has_password"])
        self.assertEqual(self.client.post(self.password_url, {"new_password": "First!Pass6492"}).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("First!Pass6492"))

    def test_avatar_upload_reload_and_remove(self):
        with tempfile.TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            content = io.BytesIO()
            Image.new("RGB", (8, 8), "blue").save(content, "PNG")
            file = SimpleUploadedFile("avatar.png", content.getvalue(), content_type="image/png")
            response = self.client.patch(self.url, {"avatar": file}, format="multipart")
            self.assertEqual(response.status_code, 200, response.data)
            self.assertIn("avatar", self.client.get(self.url).data["data"]["avatar"])
            self.assertEqual(self.client.patch(self.url, {"avatar": None}, format="json").status_code, 200)
            self.assertIsNone(self.client.get(self.url).data["data"]["avatar"])

    def test_invalid_avatar_rejected(self):
        file = SimpleUploadedFile("avatar.svg", b"<svg></svg>", content_type="image/svg+xml")
        self.assertEqual(self.client.patch(self.url, {"avatar": file}, format="multipart").status_code, 400)
