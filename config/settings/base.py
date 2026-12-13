"""Settings base del proyecto SoftwareTextil con Django + DRF + PostgreSQL."""

import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "inventario" / "dist"


def _cargar_env(ruta: Path) -> None:
    """Vuelca `.env` en el entorno, sin dependencias externas.

    Las variables ya definidas en el entorno tienen prioridad, de modo que la
    configuracion del despliegue siempre gana sobre el archivo local.
    """
    if not ruta.is_file():
        return
    for cruda in ruta.read_text(encoding="utf-8").splitlines():
        linea = cruda.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, _, valor = linea.partition("=")
        os.environ.setdefault(clave.strip(), valor.strip().strip("\"'"))


_cargar_env(BASE_DIR / ".env")

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY", "dev-insecure-key-change-me-solo-para-desarrollo-local"
)
DEBUG = False
ALLOWED_HOSTS: list[str] = []

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "apps.usuarios",
    "apps.catalogo",
    "apps.inventario",
    "apps.ventas",
    "apps.compartido",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # El build de React tiene prioridad sobre la antigua plantilla de
        # autenticacion. `templates/` se conserva para vistas Django auxiliares.
        "DIRS": [FRONTEND_DIST_DIR, BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "software_textil"),
        "USER": os.environ.get("DB_USER", "postgres"),
        "PASSWORD": os.environ.get("DB_PASSWORD", "postgres"),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
        )
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-pe"
TIME_ZONE = "America/Lima"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [
    BASE_DIR / "static",
    ("zuren", FRONTEND_DIST_DIR),
]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.usuarios.presentation.authentication.JWTAutenticacion",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
    "DEFAULT_PARSER_CLASSES": [
        "rest_framework.parsers.JSONParser",
        "rest_framework.parsers.FormParser",
        "rest_framework.parsers.MultiPartParser",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

# JWT sin estado: el acceso dura poco y se renueva con /api/auth/refresh/
# mientras la sesion (8 h) siga activa. Ver apps/usuarios/infrastructure/tokens.py.
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(hours=8),
    "ALGORITHM": "HS256",
    "AUTH_HEADER_TYPES": ("Bearer",),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "SoftwareTextil API",
    "DESCRIPTION": (
        "API REST del monolito modular SoftwareTextil (Django REST Framework). "
        "Modulos: usuarios, catalogo, inventario y ventas (carrito, pedidos, "
        "pagos y despachos). Autenticacion: Bearer JWT obtenido en "
        "/api/auth/login/ y renovado en /api/auth/refresh/."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "SERVERS": [{"url": "http://127.0.0.1:8000", "description": "Local"}],
    "TAGS": [
        {"name": "auth", "description": "Login, registro, perfil y JWT"},
        {"name": "usuarios", "description": "Gestion de usuarios"},
        {"name": "roles", "description": "Roles del sistema"},
        {"name": "categorias", "description": "Catalogo: categorias"},
        {"name": "tipos-producto", "description": "Catalogo: tipos de producto"},
        {"name": "prendas", "description": "Catalogo: prendas"},
        {"name": "variantes", "description": "Catalogo: variantes"},
        {"name": "stock", "description": "Inventario: stock y reportes"},
        {"name": "movimientos", "description": "Inventario: movimientos"},
        {"name": "carrito", "description": "Ventas: carrito de compras"},
        {"name": "pedidos", "description": "Ventas: pedidos y reservas de stock"},
        {"name": "pagos", "description": "Ventas: registro y aprobacion de pagos"},
        {"name": "despachos", "description": "Ventas: guias de despacho"},
    ],
}
