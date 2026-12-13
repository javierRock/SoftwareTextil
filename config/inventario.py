"""Composición de los casos de uso de inventario."""

from apps.catalogo.infrastructure.repositories import (
    DjangoRepositorioCatalogo,
    DjangoRepositorioPrenda,
    DjangoRepositorioVariante,
)
from apps.inventario.application.reportes import ServicioReporteInventario
from apps.inventario.application.services import ServicioInventario
from apps.inventario.infrastructure.repositories import (
    DjangoRepositorioAlertaStock,
    DjangoRepositorioInventario,
    DjangoRepositorioMovimiento,
)


def construir_inventario() -> ServicioInventario:
    return ServicioInventario(
        DjangoRepositorioInventario(),
        DjangoRepositorioMovimiento(),
        DjangoRepositorioAlertaStock(),
        DjangoRepositorioVariante(),
        DjangoRepositorioCatalogo(),
    )


def construir_reporte_inventario() -> ServicioReporteInventario:
    return ServicioReporteInventario(construir_inventario(), DjangoRepositorioPrenda())
