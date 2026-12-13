import pytest
from django.http import HttpResponse

from config.middleware import cabeceras_web


@pytest.mark.parametrize(
    ("ruta", "estilos_en_linea"),
    [("/", False), ("/api/docs/", True)],
)
def test_cabeceras_de_produccion_protegen_paginas_html(rf, ruta, estilos_en_linea):
    resultado = cabeceras_web(lambda _: HttpResponse())(rf.get(ruta))
    politica = resultado["Content-Security-Policy"]

    assert "frame-ancestors 'none'" in politica
    assert "script-src 'self';" in politica
    assert ("'unsafe-inline'" in politica) == estilos_en_linea


def test_cabeceras_de_produccion_para_json(rf):
    api = cabeceras_web(lambda _: HttpResponse(content_type="application/json"))
    resultado = api(rf.get("/api/stock/"))

    assert resultado["Cross-Origin-Resource-Policy"] == "same-origin"
    assert "camera=()" in resultado["Permissions-Policy"]
    assert "Content-Security-Policy" not in resultado
