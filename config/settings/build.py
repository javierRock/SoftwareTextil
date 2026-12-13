"""Settings aislados para checks y recolección de archivos estáticos."""

from config.settings.base import (  # noqa: F401
    BASE_DIR,
    FRONTEND_DIST_DIR,
    SECRET_KEY,
    INSTALLED_APPS,
    MIDDLEWARE,
    ROOT_URLCONF,
    TEMPLATES,
    WSGI_APPLICATION,
    DATABASES,
    AUTH_PASSWORD_VALIDATORS,
    LANGUAGE_CODE,
    TIME_ZONE,
    USE_I18N,
    USE_TZ,
    STATIC_URL,
    STATICFILES_DIRS,
    MEDIA_URL,
    MEDIA_ROOT,
    DEFAULT_AUTO_FIELD,
    REST_FRAMEWORK,
    SIMPLE_JWT,
    SPECTACULAR_SETTINGS,
)

DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]
STATIC_ROOT = BASE_DIR / "build" / "staticfiles"
