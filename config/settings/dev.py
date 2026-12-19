"""Settings de desarrollo. Usa el mismo PostgreSQL que produccion.

Compartir motor con produccion es lo que permite que las restricciones del
esquema (CHECK, indices parciales y unicidad sobre `Lower(...)`) se validen en
las pruebas y no recien al desplegar. `make db-up` inicia PostgreSQL de
pruebas en un socket local.
"""

from config.settings.base import (  # noqa: F401
    AUTH_PASSWORD_VALIDATORS,
    BASE_DIR,
    DATABASES,
    DEFAULT_AUTO_FIELD,
    FRONTEND_DIST_DIR,
    INSTALLED_APPS,
    LANGUAGE_CODE,
    MEDIA_ROOT,
    MEDIA_URL,
    MIDDLEWARE,
    REST_FRAMEWORK,
    ROOT_URLCONF,
    SECRET_KEY,
    SIMPLE_JWT,
    SPECTACULAR_SETTINGS,
    STATIC_URL,
    STATICFILES_DIRS,
    TEMPLATES,
    TIME_ZONE,
    USE_I18N,
    USE_TZ,
    WSGI_APPLICATION,
)

DEBUG = True
ALLOWED_HOSTS = ["*"]
