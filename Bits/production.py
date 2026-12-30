"""Deployment settings. Set DJANGO_SETTINGS_MODULE=Bits.production in the service."""
from django.core.exceptions import ImproperlyConfigured

from .settings import *

DEBUG = False
SECRET_KEY = os.environ['DJANGO_SECRET_KEY']
SMS_API_KEY = os.environ['SMS_API_KEY']
ALLOWED_HOSTS = [s.strip() for s in os.environ['DJANGO_ALLOWED_HOSTS'].split(',') if s.strip()]
CORS_ORIGIN_ALLOW_ALL = False
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [s.strip() for s in os.environ['SHOP_ORIGINS'].split(',') if s.strip()]
# The packaged desktop renderer uses file:// with an opaque origin.
CORS_ALLOWED_ORIGINS.append('null')
CSRF_TRUSTED_ORIGINS = [s for s in CORS_ALLOWED_ORIGINS if s != 'null']
STATIC_ROOT = BASE_DIR / 'staticfiles'
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 3600
if os.getenv('TRUST_HTTPS_PROXY') == '1':
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

for key in ('DJANGO_SECRET_KEY', 'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_HOST'):
    if not os.getenv(key, '').strip():
        raise ImproperlyConfigured(f'{key} is required in production.')

DATABASES = {'default': {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': os.environ['POSTGRES_DB'], 'USER': os.environ['POSTGRES_USER'],
    'PASSWORD': os.environ['POSTGRES_PASSWORD'], 'HOST': os.environ['POSTGRES_HOST'],
    'PORT': os.getenv('POSTGRES_PORT', '5432'),
}}
