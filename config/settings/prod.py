"""Production settings for containerized SmartKids Hub deployment."""
import os
from .base import *  # noqa: F401, F403

DEBUG = False

if SECRET_KEY == "django-insecure-change-me-in-production":  # noqa: F405
    raise ValueError("DJANGO_SECRET_KEY must be set to a strong secret in production.")

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "True").lower() == "true"
CSRF_COOKIE_SECURE = os.getenv("CSRF_COOKIE_SECURE", "True").lower() == "true"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
