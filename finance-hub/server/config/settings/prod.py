from .base import *  # noqa

DEBUG = False

if SECRET_KEY == "dev-insecure-change-me":
    raise RuntimeError("Set DJANGO_SECRET_KEY for production.")
if FIELD_CIPHER.endswith("NoOpCipher"):
    raise RuntimeError("Production must use an encrypting FIELD_CIPHER (FernetCipher or KMS).")

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
