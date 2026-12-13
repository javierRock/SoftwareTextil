import pytest
from django.http import HttpResponse

from config.middleware import cabeceras_web


@pytest.mark.parametrize("tipo", ["text/html; charset=utf-8", "application/json"])
def test_cabeceras_de_produccion_protegen_html_y_recursos(rf, tipo):
    def respuesta(_request):
        return HttpResponse(content_type=tipo)

    resultado = cabeceras_web(respuesta)(rf.get("/"))

    assert resultado["Cross-Origin-Resource-Policy"] == "same-origin"
    assert "camera=()" in resultado["Permissions-Policy"]
    if tipo.startswith("text/html"):
        assert "frame-ancestors 'none'" in resultado["Content-Security-Policy"]
    else:
        assert "Content-Security-Policy" not in resultado
