"""Comprueba el contrato publicado por Swagger a partir de los controladores."""

import pytest
from rest_framework.test import APIClient


def test_esquema_publica_el_cuerpo_del_retiro_y_respuestas_de_error():
    respuesta = APIClient().get("/api/schema/", {"format": "json"})
    assert respuesta.status_code == 200
    esquema = respuesta.json()
    rutas = esquema["paths"]
    retiro = rutas["/api/ventas/carritos/{id}/items/"]["delete"]
    assert retiro["requestBody"]["required"]
    referencia = retiro["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    cuerpo = esquema["components"]["schemas"][referencia.rsplit("/", 1)[-1]]
    assert "variante_id" in cuerpo["required"]
    assert set(retiro["responses"]) == {"200", "400", "401", "403", "404"}

    movimientos = rutas["/api/movimientos/"]["get"]
    assert movimientos["parameters"][0]["required"]
    assert set(movimientos["responses"]) == {"200", "400", "401", "403"}
    assert set(rutas["/api/auth/login/"]["post"]["responses"]) == {
        "200",
        "400",
        "401",
        "403",
    }


@pytest.mark.parametrize("ruta", ["/api/docs/", "/api/redoc/"])
def test_documentacion_interactiva_publica(ruta):
    assert APIClient().get(ruta).status_code == 200
