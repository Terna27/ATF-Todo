import os
from pathlib import Path
from urllib.parse import urlsplit

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Static files configuration
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

# Security configuration
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"

secret_key = os.environ.get("DJANGO_SECRET_KEY")

if not DEBUG and not secret_key:
    raise ImproperlyConfigured(
        "Set DJANGO_SECRET_KEY for production."
    )

SECRET_KEY = secret_key or "django-insecure-local-development-only"

app_origin = os.environ.get("APP_ORIGIN") or os.environ.get(
    "RENDER_EXTERNAL_URL", ""
)

public_url = urlsplit(app_origin)

if not DEBUG and (
    public_url.scheme != "https"
    or not public_url.hostname
    or public_url.path
    or public_url.query
    or public_url.fragment
):
    raise ImproperlyConfigured(
        "Set APP_ORIGIN to the public HTTPS origin."
    )

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"] if DEBUG else []

if public_url.hostname:
    ALLOWED_HOSTS.append(public_url.hostname)

# Installed applications
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    "accounts",
    "lists",
]

# Middleware
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "cadre.urls"
WSGI_APPLICATION = "cadre.wsgi.application"

# Template configuration
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {
        "context_processors": [
            "django.template.context_processors.request"
        ]
    },
}]

# Database configuration
# Use PostgreSQL when DATABASE_URL is provided.
# Otherwise, use SQLite for local development.

database_url = os.environ.get("DATABASE_URL")

if database_url:
    database = dj_database_url.parse(
        database_url,
        conn_max_age=60,
        conn_health_checks=True,
        ssl_require=True,
    )

    if database["ENGINE"] != "django.db.backends.postgresql":
        raise ImproperlyConfigured(
            "DATABASE_URL must point to a PostgreSQL database."
        )

else:
    data_dir = Path(
        os.environ.get("DATA_DIR", BASE_DIR / "data")
    )

    data_dir.mkdir(parents=True, exist_ok=True)

    database = {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": data_dir / "django.sqlite3",
    }

DATABASES = {"default": database}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Authentication
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"
    },
]

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "lists"
LOGOUT_REDIRECT_URL = "login"

# Session and production security
SESSION_COOKIE_AGE = 7 * 24 * 60 * 60
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0

if os.environ.get("TRUST_PROXY_HTTPS") == "1":
    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https",
    )