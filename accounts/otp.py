import hmac
import hashlib
import secrets
import logging

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

OTP_TTL = 120          # اعتبار کد (ثانیه)
RESEND_COOLDOWN = 60   # فاصله‌ی بین دو ارسال
MAX_ATTEMPTS = 5       # تعداد تلاش ناموفق مجاز


class OTPError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _hash(phone: str, code: str):
    return hmac.new(
        settings.SECRET_KEY.encode(),
        f"{phone}:{code}".encode(),
        hashlib.sha256,
    ).hexdigest()


def _keys(phone):
    return (
        f"otp:code:{phone}",
        f"otp:attempts:{phone}",
        f"otp:cooldown:{phone}",
    )


def send_sms(phone: str, code: str):
    # if settings.DEBUG:
    #     logger.warning("DEV OTP for %s: %s", phone, code)
    #     return

    message_text = f"کد ورود به وبسایت سه بیت رایانه {code} میباشد"

    response = requests.post(
        settings.SMS_API_URL,
        json={
            "lineNumber": "30002101007292",
            "mobiles": [phone],
            "messageTexts": [message_text],
        },
        headers={
            "x-api-key": settings.SMS_API_KEY,
            "Accept": "text/plain",
            "Content-Type": "application/json",
        },
        timeout=10,
    )
    response.raise_for_status()

    body = response.json()
    if body.get("status") != 1:
        raise RuntimeError(f"SMS provider error: {body}")


def send_otp(phone: str) -> None:
    code_key, attempts_key, cooldown_key = _keys(phone)

    if cache.get(cooldown_key):
        raise OTPError("لطفاً کمی صبر کنید و دوباره تلاش کنید.", 429)

    code = f"{secrets.randbelow(10**6):06d}"

    cache.set(code_key, _hash(phone, code), OTP_TTL)
    print(f"code: {code}")
    cache.set(attempts_key, 0, OTP_TTL)
    cache.set(cooldown_key, 1, RESEND_COOLDOWN)

    try:
        send_sms(phone, code)
    except Exception:
        logger.exception("SMS sending failed")
        cache.delete_many([code_key, attempts_key, cooldown_key])
        raise OTPError("ارسال پیامک با خطا مواجه شد. دوباره تلاش کنید.", 503)


def verify_otp(phone: str, code: str) -> None:
    code_key, attempts_key, cooldown_key = _keys(phone)

    stored = cache.get(code_key)
    if not stored:
        raise OTPError("کد منقضی شده یا ارسال نشده است.")

    if cache.get(attempts_key, 0) >= MAX_ATTEMPTS:
        cache.delete_many([code_key, attempts_key])
        raise OTPError("تعداد تلاش‌های مجاز تمام شد. کد جدید دریافت کنید.", 429)

    if not hmac.compare_digest(stored, _hash(phone, code)):
        try:
            cache.incr(attempts_key)
        except ValueError:
            cache.set(attempts_key, 1, OTP_TTL)
        raise OTPError("کد تایید اشتباه است.")

    # موفق: کد یک‌بار مصرف است
    cache.delete_many([code_key, attempts_key, cooldown_key])