"""Cabeceras para las páginas de la SPA y los recursos bajo el mismo origen."""

CSP = (
    "default-src 'self'; base-uri 'self'; form-action 'self'; "
    "frame-ancestors 'none'; object-src 'none'; "
    "script-src 'self'; style-src 'self' https://fonts.googleapis.com; "
    "font-src 'self' data: https://fonts.gstatic.com; img-src 'self' data:; "
    "worker-src 'self' blob:"
)
# Swagger, ReDoc, el admin y la API navegable renderizan estilos en sus plantillas.
_CSP_DOCUMENTACION = CSP.replace("style-src 'self'", "style-src 'self' 'unsafe-inline'")


def cabeceras_web(get_response):
    def middleware(request):
        respuesta = get_response(request)
        respuesta.headers.setdefault(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        respuesta.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        if respuesta.headers.get("Content-Type", "").startswith("text/html"):
            politica = (
                _CSP_DOCUMENTACION
                if request.path_info.startswith(("/api/", "/admin/"))
                else CSP
            )
            respuesta.headers.setdefault("Content-Security-Policy", politica)
        return respuesta

    return middleware
