"""Genera docs/api/README.md (endpoints por modulo) desde docs/api/openapi.yaml.

Uso: uv run python manage.py spectacular --file docs/api/openapi.yaml --validate
     uv run python scripts/generar_docs_api.py
"""

from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
ESQUEMA = RAIZ / "docs" / "api" / "openapi.yaml"
SALIDA = RAIZ / "docs" / "api" / "README.md"
METODOS = ("get", "post", "put", "patch", "delete")
MODULOS = {
    "auth": "Usuarios · Autenticación",
    "usuarios": "Usuarios · Gestión de usuarios",
    "roles": "Usuarios · Roles",
    "categorias": "Catálogo · Categorías",
    "tipos-producto": "Catálogo · Tipos de producto",
    "prendas": "Catálogo · Prendas",
    "variantes": "Catálogo · Variantes",
    "stock": "Inventario · Stock y reportes",
    "movimientos": "Inventario · Movimientos",
    "carrito": "Ventas · Carrito",
    "pedidos": "Ventas · Pedidos",
    "pagos": "Ventas · Pagos",
    "despachos": "Ventas · Despachos",
}
ENCABEZADO = """# API REST de SoftwareTextil

> Archivo generado por `scripts/generar_docs_api.py` desde `openapi.yaml`.

El monolito modular publica sus servicios REST bajo `/api/`. La documentación se
genera desde el código con [drf-spectacular](https://drf-spectacular.readthedocs.io/)
(OpenAPI 3.0) y `make django-check` falla si el esquema tiene errores o advertencias.

| Recurso | URL con `runserver` |
| --- | --- |
| Swagger UI (probar endpoints) | http://127.0.0.1:8000/api/docs/ |
| ReDoc (lectura) | http://127.0.0.1:8000/api/redoc/ |
| Esquema OpenAPI | http://127.0.0.1:8000/api/schema/ |
| Esquema versionado | [`openapi.yaml`](openapi.yaml) |
| Pruebas BDD de la API | [`tests/api/postman/`](../../tests/api/postman/) |
| Especificación BDD | [Dado/Cuando/Entonces](especificaciones-bdd.md) |

## Autenticación JWT

1. `POST /api/auth/login/` con `{username, password}` devuelve `access` (JWT de 30 min)
   y `refresh` (JWT válido hasta el fin de la sesión, 8 h). `token` es un alias de
   `access` que se mantiene para los clientes anteriores.
2. Cada petición protegida envía `Authorization: Bearer <access>`. El token lleva
   `usuario_id`, `sid` (la sesión) y `rol`, firmados con HS256.
3. Cuando el acceso vence, `POST /api/auth/refresh/` con `{refresh}` entrega un nuevo
   `access`. La SPA lo hace sola al recibir un 401 y reintenta la petición una vez.
4. El logout, cerrar las otras sesiones, cambiar la contraseña o desactivar al usuario
   revocan la sesión: desde ese momento sus JWT responden 401.

En Swagger UI: ejecuta `/api/auth/login/` con *Try it out*, copia `access` y pégalo en
**Authorize**.
"""


def acceso(operacion: dict) -> str:
    seguridad = operacion.get("security")
    if seguridad is None or {} in seguridad:
        return "Pública"
    return "JWT"


def main() -> None:
    esquema = yaml.safe_load(ESQUEMA.read_text(encoding="utf-8"))
    por_modulo: dict[str, list[str]] = {}
    for ruta, operaciones in esquema["paths"].items():
        for metodo in METODOS:
            operacion = operaciones.get(metodo)
            if operacion is None:
                continue
            modulo = operacion.get("tags", ["otros"])[0]
            por_modulo.setdefault(modulo, []).append(
                f"| `{metodo.upper()}` | `{ruta}` | "
                f"{operacion.get('summary', '')} | {acceso(operacion)} |"
            )
    total = sum(len(filas) for filas in por_modulo.values())
    lineas = [
        ENCABEZADO,
        "## Endpoints por módulo",
        "",
        f"{total} operaciones en {len(por_modulo)} grupos.",
        "",
    ]
    for modulo in [*MODULOS, *sorted(set(por_modulo) - set(MODULOS))]:
        if modulo not in por_modulo:
            continue
        lineas += [
            f"### {MODULOS.get(modulo, modulo)}",
            "",
            "| Método | Ruta | Operación | Acceso |",
            "| --- | --- | --- | --- |",
            *por_modulo[modulo],
            "",
        ]
    SALIDA.write_text("\n".join(lineas), encoding="utf-8")


if __name__ == "__main__":
    main()
