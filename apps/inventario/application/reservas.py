"""Operaciones de inventario para pedidos con unidades reservadas."""

from collections.abc import Iterable
from operator import itemgetter

from apps.inventario.domain.excepciones import (
    StockNoEncontradoError,
    UsuarioResponsableRequeridoError,
)
from apps.inventario.domain.repositorios import (
    RepositorioInventario,
    RepositorioMovimientoInventario,
)


def consumir_reservas(
    cantidades: Iterable[tuple[str, int]],
    *,
    inventario: RepositorioInventario,
    movimientos: RepositorioMovimientoInventario,
    motivo: str,
    responsable_id: str | None,
) -> None:
    """Descuenta reservas y registra las salidas en la transacción del llamador."""
    reservas = sorted(cantidades, key=itemgetter(0))
    if not reservas:
        return
    if not responsable_id:
        raise UsuarioResponsableRequeridoError(
            "El consumo de reservas requiere un usuario responsable"
        )

    # Todos los despachos toman los bloqueos de stock en el mismo orden.
    for variante_id, cantidad in reservas:
        stock = inventario.buscar_por_variante_bloqueada(variante_id)
        if stock is None:
            raise StockNoEncontradoError(
                "No existe stock para una variante del despacho"
            )
        movimiento = stock.despachar_reserva(cantidad, motivo, responsable_id)
        inventario.guardar(stock)
        movimientos.guardar(movimiento)
