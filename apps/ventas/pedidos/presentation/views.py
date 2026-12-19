"""Views DRF para pedidos.

La vista tiene una sola responsabilidad (SRP): traducir HTTP a casos de uso y
el resultado a una respuesta. No consulta el ORM ni instancia repositorios
concretos; los recibe de las fabricas del modulo a traves de atributos de
clase, que las pruebas pueden reemplazar por dobles en memoria (DIP).
"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import BasePermission
from rest_framework.response import Response

from apps.compartido.domain.errors import DominioError
from apps.compartido.presentation.permissions import (
    EsAdministrador,
    EsCliente,
    EsPersonalInventario,
)
from apps.compartido.presentation.schema import (
    ID_UUID,
    REQUIERE_ROL,
    VENTAS_INVALIDA,
    VENTAS_OBJETO,
)
from apps.ventas.pedidos.domain.errors import PedidoNoPerteneceAClienteError
from apps.ventas.pedidos.infrastructure.factories import (
    construir_consulta_pedidos,
    construir_servicio_pedidos,
)
from apps.ventas.pedidos.presentation.errores import respuesta_de_error_pedido
from apps.ventas.pedidos.presentation.serializers import (
    CrearPedidoSerializer,
    PedidoSerializer,
)
from apps.ventas.presentation.errores import respuesta_entrada_invalida


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                "cliente_id", OpenApiTypes.UUID, description="Filtro para personal."
            )
        ],
        responses={200: PedidoSerializer(many=True), **REQUIERE_ROL},
    ),
    retrieve=extend_schema(
        parameters=[ID_UUID], responses={200: PedidoSerializer, **VENTAS_OBJETO}
    ),
    create=extend_schema(
        request=CrearPedidoSerializer,
        responses={201: PedidoSerializer, **VENTAS_OBJETO, **VENTAS_INVALIDA},
    ),
    cancelar=extend_schema(
        parameters=[ID_UUID],
        request=None,
        responses={200: PedidoSerializer, **VENTAS_OBJETO, **VENTAS_INVALIDA},
    ),
)
class PedidoViewSet(viewsets.ViewSet):
    serializer_class = PedidoSerializer
    construir_servicio = staticmethod(construir_servicio_pedidos)
    construir_consulta = staticmethod(construir_consulta_pedidos)

    def get_permissions(self) -> list[BasePermission]:
        clases = [EsCliente | EsAdministrador | EsPersonalInventario]
        if self.action in {"create", "cancelar"}:
            clases = [EsCliente]
        return [clase() for clase in clases]

    def list(self, request):
        cliente_id = str(request.user.id)
        if request.user.rol.casefold() in {
            "administrador",
            "encargado de inventario",
        }:
            cliente_id = request.query_params.get("cliente_id")
        pedidos = self.construir_consulta().listar(cliente_id)
        return Response(PedidoSerializer(pedidos, many=True).data)

    def create(self, request):
        serializer = CrearPedidoSerializer(data=request.data)
        if not serializer.is_valid():
            return respuesta_entrada_invalida(serializer.errors)
        try:
            pedido = self.construir_servicio().generar_desde_carrito(
                carrito_id=serializer.validated_data["carrito_id"],
                cliente_id=str(request.user.id),
            )
        except DominioError as exc:
            return respuesta_de_error_pedido(exc)
        return Response(PedidoSerializer(pedido).data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None):
        try:
            pedido = self.construir_consulta().obtener(pk)
            if request.user.rol.casefold() not in {
                "administrador",
                "encargado de inventario",
            } and pedido.cliente_id != str(request.user.id):
                raise PedidoNoPerteneceAClienteError
        except DominioError as exc:
            return respuesta_de_error_pedido(exc)
        return Response(PedidoSerializer(pedido).data)

    @action(detail=True, methods=["post"], url_path="cancelar")
    def cancelar(self, request, pk=None):
        try:
            pedido = self.construir_servicio().cancelar(
                pk, cliente_id=str(request.user.id)
            )
        except DominioError as exc:
            return respuesta_de_error_pedido(exc)
        return Response(PedidoSerializer(pedido).data, status=status.HTTP_200_OK)
