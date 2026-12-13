"""La documentacion OpenAPI (Practica 08) se genera y publica sin errores."""

import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_esquema_openapi_documenta_modulos_y_jwt() -> None:
    respuesta = APIClient().get("/api/schema/", {"format": "json"})

    assert respuesta.status_code == 200
    esquema = respuesta.json()
    assert esquema["openapi"].startswith("3.")
    assert esquema["components"]["securitySchemes"]["jwtAuth"] == {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
    rutas = esquema["paths"]
    for ruta in (
        "/api/auth/login/",
        "/api/auth/refresh/",
        "/api/prendas/",
        "/api/stock/",
        "/api/ventas/pedidos/",
        "/api/ventas/pagos/{id}/aprobar/",
        "/api/ventas/despachos/{id}/confirmar/",
    ):
        assert ruta in rutas
    login = rutas["/api/auth/login/"]["post"]
    assert "requestBody" in login
    assert "200" in login["responses"]


@pytest.mark.parametrize("ruta", ["/api/docs/", "/api/redoc/"])
def test_swagger_y_redoc_son_publicos(ruta: str) -> None:
    assert APIClient().get(ruta).status_code == 200
