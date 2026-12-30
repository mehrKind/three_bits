"""
WSGI config for Bits project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

from Bits.environment import configure_settings

from django.core.wsgi import get_wsgi_application

configure_settings()

application = get_wsgi_application()
