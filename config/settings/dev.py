"""Settings de desarrollo. Usa el mismo PostgreSQL que produccion.

Compartir motor con produccion es lo que permite que las restricciones del
esquema (CHECK, indices parciales y unicidad sobre `Lower(...)`) se validen en
las pruebas y no recien al desplegar. El contenedor se levanta con
`docker compose up -d`.
"""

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

DEBUG = True
ALLOWED_HOSTS = ["*"]
