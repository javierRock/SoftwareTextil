"""Parámetros compartidos por las rutas REST."""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter

ID_UUID = OpenApiParameter("id", OpenApiTypes.UUID, OpenApiParameter.PATH)
