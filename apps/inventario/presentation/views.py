"""Views DRF para inventario."""

from typing import ClassVar

from django.http import HttpResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.compartido.presentation.permissions import EsPersonalInventario
from apps.compartido.presentation.schema import (
    CONFLICTO,
    ENTRADA_INVALIDA,
    ID_UUID,
    NO_ENCONTRADO,
    REQUIERE_ROL,
)
from apps.inventario.application.services import ServicioInventario
from apps.inventario.domain.excepciones import (
    InventarioError,
    UsuarioResponsableRequeridoError,
)
from apps.inventario.presentation.errores import respuesta_de_error_inventario
from apps.inventario.presentation.serializers import (
    AjusteStockSerializer,
    CategoriaStockAgrupadaSerializer,
    CrearStockSerializer,
    MovimientoSerializer,
    MovimientoStockSerializer,
    ReporteInventarioQuerySerializer,
    StockSerializer,
    VarianteStockBajoMinimoSerializer,
)
from config.inventario import construir_inventario as _servicio
from config.inventario import construir_reporte_inventario as _servicio_reporte

_MOVIMIENTO_RESPUESTAS = {
    201: MovimientoSerializer,
    **REQUIERE_ROL,
    **ENTRADA_INVALIDA,
    **NO_ENCONTRADO,
}


def _responsable(request) -> str:
    """El responsable del movimiento sale de la sesion autenticada.

    Tomarlo del cuerpo de la peticion permitiria que cualquiera registrara
    movimientos a nombre de otro usuario.
    """
    usuario = getattr(request, "user", None)
    if usuario is None or not usuario.is_authenticated:
        raise UsuarioResponsableRequeridoError("Usuario responsable requerido")
    return str(usuario.id)


@extend_schema_view(
    list=extend_schema(responses={200: StockSerializer(many=True), **REQUIERE_ROL}),
    retrieve=extend_schema(
        parameters=[ID_UUID],
        responses={200: StockSerializer, **REQUIERE_ROL, **NO_ENCONTRADO},
    ),
    create=extend_schema(
        request=CrearStockSerializer,
        responses={
            201: StockSerializer,
            **REQUIERE_ROL,
            **ENTRADA_INVALIDA,
            **NO_ENCONTRADO,
            **CONFLICTO,
        },
    ),
)
class StockViewSet(viewsets.ViewSet):
    permission_classes: ClassVar[list] = [EsPersonalInventario]
    serializer_class = StockSerializer

    def list(self, request):
        return Response(StockSerializer(_servicio().listar_stock(), many=True).data)

    @extend_schema(
        parameters=[OpenApiParameter("categoria_id", OpenApiTypes.UUID)],
        responses={
            200: CategoriaStockAgrupadaSerializer(many=True),
            **REQUIERE_ROL,
            **NO_ENCONTRADO,
        },
    )
    @action(detail=False, methods=["get"], url_path="por-categoria")
    def por_categoria(self, request):
        categoria_id = request.query_params.get("categoria_id") or None
        try:
            resumen = _servicio().listar_stock_por_categoria(categoria_id)
        except InventarioError as error:
            return respuesta_de_error_inventario(error)
        return Response(CategoriaStockAgrupadaSerializer(resumen, many=True).data)

    @extend_schema(
        responses={200: VarianteStockBajoMinimoSerializer(many=True), **REQUIERE_ROL}
    )
    @action(detail=False, methods=["get"], url_path="bajo-minimo")
    def bajo_minimo(self, request):
        alertas = _servicio().listar_stock_bajo_minimo()
        return Response(VarianteStockBajoMinimoSerializer(alertas, many=True).data)

    @extend_schema(
        parameters=[ReporteInventarioQuerySerializer],
        responses={
            (200, "application/pdf"): OpenApiTypes.BINARY,
            (
                200,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ): OpenApiTypes.BINARY,
            **REQUIERE_ROL,
            **ENTRADA_INVALIDA,
            **NO_ENCONTRADO,
        },
    )
    @action(detail=False, methods=["get"], url_path="reporte")
    def reporte(self, request):
        serializer = ReporteInventarioQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        try:
            archivo = _servicio_reporte().generar_archivo(
                formato=serializer.validated_data["formato"],
                categoria_id=serializer.validated_data.get("categoria_id") or None,
            )
        except InventarioError as error:
            return respuesta_de_error_inventario(error)
        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        respuesta = HttpResponse(archivo.contenido, content_type=archivo.content_type)
        respuesta["Content-Disposition"] = (
            f'attachment; filename="{archivo.nombre_archivo}"'
        )
        return respuesta

    def create(self, request):
        serializer = CrearStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        try:
            stock = _servicio().crear_stock(
                variante_id=str(datos["variante_id"]),
                stock_inicial=datos["stock_inicial"],
                stock_minimo=datos["stock_minimo"],
                ubicacion=datos["ubicacion"],
            )
        except InventarioError as error:
            return respuesta_de_error_inventario(error)
        return Response(StockSerializer(stock).data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None):
        stock = _servicio().consultar_stock(pk)
        if stock is None:
            return Response(
                {"error": "Stock no encontrado"},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(StockSerializer(stock).data)

    @extend_schema(request=MovimientoStockSerializer, responses=_MOVIMIENTO_RESPUESTAS)
    @action(detail=False, methods=["post"], url_path="ingresos")
    def registrar_ingreso(self, request):
        return self._registrar_movimiento(
            request,
            MovimientoStockSerializer,
            self._aplicar_ingreso,
        )

    @extend_schema(request=MovimientoStockSerializer, responses=_MOVIMIENTO_RESPUESTAS)
    @action(detail=False, methods=["post"], url_path="salidas")
    def registrar_salida(self, request):
        return self._registrar_movimiento(
            request,
            MovimientoStockSerializer,
            self._aplicar_salida,
        )

    @extend_schema(request=AjusteStockSerializer, responses=_MOVIMIENTO_RESPUESTAS)
    @action(detail=False, methods=["post"], url_path="ajustes")
    def ajustar(self, request):
        return self._registrar_movimiento(
            request,
            AjusteStockSerializer,
            self._aplicar_ajuste,
        )

    @staticmethod
    def _aplicar_ingreso(servicio: ServicioInventario, datos: dict, responsable: str):
        return servicio.registrar_ingreso(
            variante_id=str(datos["variante_id"]),
            cantidad=datos["cantidad"],
            motivo=datos["motivo"],
            usuario_id=responsable,
        )

    @staticmethod
    def _aplicar_salida(servicio: ServicioInventario, datos: dict, responsable: str):
        return servicio.registrar_salida(
            variante_id=str(datos["variante_id"]),
            cantidad=datos["cantidad"],
            motivo=datos["motivo"],
            usuario_id=responsable,
        )

    @staticmethod
    def _aplicar_ajuste(servicio: ServicioInventario, datos: dict, responsable: str):
        return servicio.ajustar_stock(
            variante_id=str(datos["variante_id"]),
            nueva_cantidad=datos["nueva_cantidad"],
            motivo=datos["motivo"],
            usuario_id=responsable,
        )

    @staticmethod
    def _registrar_movimiento(request, clase_serializer, aplicar):
        """Las tres acciones comparten validar, aplicar y devolver 201."""
        serializer = clase_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            responsable = _responsable(request)
            movimiento = aplicar(_servicio(), serializer.validated_data, responsable)
        except InventarioError as error:
            return respuesta_de_error_inventario(error)
        return Response(
            MovimientoSerializer(movimiento).data,
            status=status.HTTP_201_CREATED,
        )


class MovimientoViewSet(viewsets.ViewSet):
    permission_classes: ClassVar[list] = [EsPersonalInventario]
    serializer_class = MovimientoSerializer

    @extend_schema(
        parameters=[OpenApiParameter("stock_id", OpenApiTypes.UUID, required=True)],
        responses={
            200: MovimientoSerializer(many=True),
            **REQUIERE_ROL,
            **ENTRADA_INVALIDA,
        },
    )
    def list(self, request):
        stock_id = request.query_params.get("stock_id")
        if not stock_id:
            return Response(
                {"error": "Indica el stock cuyos movimientos quieres consultar"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        movimientos = _servicio().listar_movimientos(stock_id)
        return Response(MovimientoSerializer(movimientos, many=True).data)
