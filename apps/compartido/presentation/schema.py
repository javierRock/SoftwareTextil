"""Parámetros y respuestas de error compartidos por las rutas REST."""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse

ID_UUID = OpenApiParameter("id", OpenApiTypes.UUID, OpenApiParameter.PATH)

TEXTO = {"type": "string"}
MENSAJE_ERROR = {
    "type": "object",
    "required": ["error"],
    "properties": {"error": TEXTO},
}
DETALLE = {
    "type": "object",
    "required": ["detail"],
    "properties": {"detail": TEXTO},
}
ERRORES_CAMPOS = {
    "type": "object",
    "additionalProperties": {"type": "array", "items": TEXTO},
}
ERROR_USUARIO = {
    **MENSAJE_ERROR,
    "properties": {
        "error": {"oneOf": [TEXTO, {"type": "array", "items": TEXTO}]},
    },
}
ERROR_VENTAS = {
    "type": "object",
    "required": ["codigo", "detalle"],
    "properties": {"codigo": TEXTO, "detalle": TEXTO},
}
VALIDACION_VENTAS = {
    **ERROR_VENTAS,
    "properties": {
        "codigo": TEXTO,
        "detalle": {"oneOf": [TEXTO, ERRORES_CAMPOS]},
    },
}

AUTENTICACION = {401: OpenApiResponse(DETALLE, "Autenticación ausente o inválida.")}
PERMISOS = {403: OpenApiResponse(DETALLE, "El rol no permite esta operación.")}
REQUIERE_ROL = {**AUTENTICACION, **PERMISOS}
ENTRADA_INVALIDA = {
    400: OpenApiResponse(
        {"oneOf": [MENSAJE_ERROR, ERRORES_CAMPOS, DETALLE]},
        "Datos inválidos o regla de negocio incumplida.",
    )
}
NO_ENCONTRADO = {
    404: OpenApiResponse(
        {"oneOf": [MENSAJE_ERROR, DETALLE]}, "Recurso inexistente o no visible."
    )
}
CONFLICTO = {409: OpenApiResponse(MENSAJE_ERROR, "Conflicto con el estado actual.")}
VENTAS_INVALIDA = {
    400: OpenApiResponse(
        {"oneOf": [VALIDACION_VENTAS, DETALLE]},
        "Datos inválidos o regla de negocio incumplida.",
    )
}
VENTAS_OBJETO = {
    **AUTENTICACION,
    403: OpenApiResponse(
        {"oneOf": [DETALLE, ERROR_VENTAS]}, "Rol o propietario no autorizado."
    ),
    404: OpenApiResponse(ERROR_VENTAS, "Recurso inexistente o no visible."),
}
VENTAS_CONFLICTO = {
    409: OpenApiResponse(ERROR_VENTAS, "Conflicto con el estado actual.")
}
