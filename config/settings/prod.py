from .base import *  # noqa: F403
from .base import env

DEBUG = False
SECRET_KEY = env("DJANGO_SECRET_KEY")  # obligatoria en producción

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    *MIDDLEWARE[1:],  # noqa: F405
]
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SECURE_REDIRECT_EXEMPT = [r"^health/$"]
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# En producción el backend de email por defecto debe ser SMTP, no consola.
_MAILER_BACKEND = env(
    "EMAIL_BACKEND", default="django.core.mail.backends.smtp.EmailBackend"
)
smtp_options = {
    "host": env("EMAIL_HOST", default="127.0.0.1"),
    "port": env.int("EMAIL_PORT", default=587),
    "use_tls": env.bool("EMAIL_USE_TLS", default=True),
    "use_ssl": env.bool("EMAIL_USE_SSL", default=False),
}
email_user = env("EMAIL_HOST_USER", default="")
if email_user:
    smtp_options["username"] = email_user
    smtp_options["password"] = env("EMAIL_HOST_PASSWORD", default="")
MAILERS = {
    "default": {
        "BACKEND": _MAILER_BACKEND,
        "OPTIONS": smtp_options,
    }
}
