"""Piezas comunes para documentar la API con OpenAPI (drf-spectacular).

Las vistas de los modulos usan `ViewSet`/`APIView` con serializers explicitos
por accion, asi que el esquema no se puede inferir: cada vista declara su
contrato con `extend_schema` usando estas respuestas compartidas.
"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse
from rest_framework import serializers


class ErrorSerializer(serializers.Serializer):
    """Formato de error de usuarios e inventario: `{"error": ...}`."""

    error = serializers.JSONField(help_text="Mensaje o lista de mensajes.")


class ErrorCodigoSerializer(serializers.Serializer):
    """Formato de error de ventas: `{"codigo": ..., "detalle": ...}`."""

    codigo = serializers.CharField(
        help_text="Codigo estable, p. ej. pago_ya_procesado."
    )
    detalle = serializers.JSONField(help_text="Mensaje o errores por campo.")


class MensajeSerializer(serializers.Serializer):
    mensaje = serializers.CharField()


ID_PATH = OpenApiParameter(
    "id",
    OpenApiTypes.UUID,
    OpenApiParameter.PATH,
    description="Identificador UUID del recurso.",
)

NO_AUTENTICADO = OpenApiResponse(description="Falta el token JWT o es invalido.")
SIN_PERMISO = OpenApiResponse(description="El rol del usuario no tiene permiso.")
NO_ENCONTRADO = OpenApiResponse(description="El recurso no existe.")


def errores_simples(*codigos: int) -> dict[int, OpenApiResponse]:
    return {codigo: OpenApiResponse(ErrorSerializer) for codigo in codigos}


def errores_con_codigo(*codigos: int) -> dict[int, OpenApiResponse]:
    return {codigo: OpenApiResponse(ErrorCodigoSerializer) for codigo in codigos}
