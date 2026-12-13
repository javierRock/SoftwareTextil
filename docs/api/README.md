# API REST de SoftwareTextil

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

## Endpoints por módulo

71 operaciones en 13 grupos.

### Usuarios · Autenticación

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `POST` | `/api/auth/cambiar-password/` | Cambiar mi contrasena y cerrar mis otras sesiones | JWT |
| `POST` | `/api/auth/cerrar-otras-sesiones/` | Cerrar mis otras sesiones | JWT |
| `POST` | `/api/auth/login/` | Iniciar sesion y obtener JWT | Pública |
| `POST` | `/api/auth/logout/` | Cerrar la sesion actual (revoca el JWT) | JWT |
| `GET` | `/api/auth/perfil/` | Consultar mi perfil | JWT |
| `PATCH` | `/api/auth/perfil/` | Actualizar mi perfil | JWT |
| `POST` | `/api/auth/refresh/` | Renovar el JWT de acceso | Pública |
| `POST` | `/api/auth/registro/` | Registrar un cliente | Pública |

### Usuarios · Gestión de usuarios

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/usuarios/` | Listar usuarios | JWT |
| `POST` | `/api/usuarios/` | Crear usuario con rol | JWT |
| `GET` | `/api/usuarios/{id}/` | Consultar un usuario | JWT |
| `POST` | `/api/usuarios/{id}/activar/` | Activar usuario | JWT |
| `POST` | `/api/usuarios/{id}/desactivar/` | Desactivar usuario y revocar sus sesiones | JWT |

### Usuarios · Roles

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/roles/` | Listar roles | JWT |
| `POST` | `/api/roles/` | Crear rol | JWT |
| `GET` | `/api/roles/{id}/` | Consultar un rol | JWT |

### Catálogo · Categorías

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/categorias/` | Listar categorias | Pública |
| `POST` | `/api/categorias/` | Crear categoria | JWT |
| `GET` | `/api/categorias/{id}/` | Consultar una categoria | Pública |
| `PUT` | `/api/categorias/{id}/` | Reemplazar categoria | JWT |
| `PATCH` | `/api/categorias/{id}/` | Actualizar categoria | JWT |

### Catálogo · Tipos de producto

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/tipos-producto/` | Listar tipos de producto | Pública |
| `POST` | `/api/tipos-producto/` | Crear tipo de producto | JWT |
| `GET` | `/api/tipos-producto/{id}/` | Consultar tipo de producto | Pública |
| `PUT` | `/api/tipos-producto/{id}/` | Reemplazar tipo de producto | JWT |
| `PATCH` | `/api/tipos-producto/{id}/` | Actualizar tipo de producto | JWT |
| `POST` | `/api/tipos-producto/{id}/activar/` | Activar tipo de producto | JWT |
| `POST` | `/api/tipos-producto/{id}/desactivar/` | Desactivar tipo de producto | JWT |

### Catálogo · Prendas

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/prendas/` | Buscar prendas | Pública |
| `POST` | `/api/prendas/` | Crear prenda con variantes | JWT |
| `GET` | `/api/prendas/{id}/` | Consultar una prenda | Pública |
| `PUT` | `/api/prendas/{id}/` | Reemplazar datos de una prenda | JWT |
| `PATCH` | `/api/prendas/{id}/` | Actualizar parcialmente una prenda | JWT |
| `POST` | `/api/prendas/{id}/activar/` | Publicar prenda | JWT |
| `POST` | `/api/prendas/{id}/desactivar/` | Retirar prenda | JWT |

### Catálogo · Variantes

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/variantes/` | Listar variantes | Pública |
| `POST` | `/api/variantes/` |  | JWT |
| `GET` | `/api/variantes/{id}/` | Consultar una variante | Pública |
| `PUT` | `/api/variantes/{id}/` |  | JWT |
| `PATCH` | `/api/variantes/{id}/` |  | JWT |
| `DELETE` | `/api/variantes/{id}/` |  | JWT |

### Inventario · Stock y reportes

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/stock/` | Listar stock | JWT |
| `POST` | `/api/stock/` | Registrar stock inicial de una variante | JWT |
| `GET` | `/api/stock/{id}/` | Consultar stock | JWT |
| `POST` | `/api/stock/ajustes/` | Ajustar stock a una cantidad | JWT |
| `GET` | `/api/stock/bajo-minimo/` | Variantes con stock bajo el minimo | JWT |
| `POST` | `/api/stock/ingresos/` | Registrar ingreso de mercaderia | JWT |
| `GET` | `/api/stock/por-categoria/` | Stock agrupado por categoria y prenda | JWT |
| `GET` | `/api/stock/reporte/` | Descargar reporte de inventario (PDF o XLSX) | JWT |
| `POST` | `/api/stock/salidas/` | Registrar salida de mercaderia | JWT |

### Inventario · Movimientos

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/movimientos/` | Movimientos de un stock | JWT |

### Ventas · Carrito

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/ventas/carritos/` | Listar mis carritos | JWT |
| `POST` | `/api/ventas/carritos/` | Crear carrito | JWT |
| `GET` | `/api/ventas/carritos/{id}/` | Consultar carrito | JWT |
| `POST` | `/api/ventas/carritos/{id}/items/` | Agregar una variante al carrito | JWT |
| `DELETE` | `/api/ventas/carritos/{id}/items/` | Quitar una variante del carrito | JWT |

### Ventas · Pedidos

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/ventas/pedidos/` | Listar pedidos (el cliente ve solo los suyos) | JWT |
| `POST` | `/api/ventas/pedidos/` | Generar pedido desde el carrito | JWT |
| `GET` | `/api/ventas/pedidos/{id}/` | Consultar pedido | JWT |
| `POST` | `/api/ventas/pedidos/{id}/cancelar/` | Cancelar pedido pendiente de pago | JWT |

### Ventas · Pagos

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/ventas/pagos/` | Listar pagos paginados | JWT |
| `POST` | `/api/ventas/pagos/` | Registrar pago de un pedido | JWT |
| `GET` | `/api/ventas/pagos/{id}/` | Consultar pago | JWT |
| `POST` | `/api/ventas/pagos/{id}/aprobar/` | Aprobar pago (el pedido pasa a pagado) | JWT |
| `POST` | `/api/ventas/pagos/{id}/rechazar/` | Rechazar pago | JWT |

### Ventas · Despachos

| Método | Ruta | Operación | Acceso |
| --- | --- | --- | --- |
| `GET` | `/api/ventas/despachos/` | Listar despachos | JWT |
| `POST` | `/api/ventas/despachos/` | Programar despacho de un pedido pagado | JWT |
| `GET` | `/api/ventas/despachos/{id}/` | Consultar despacho | JWT |
| `POST` | `/api/ventas/despachos/{id}/cancelar/` | Cancelar despacho | JWT |
| `POST` | `/api/ventas/despachos/{id}/confirmar/` | Confirmar despacho con guia de remision | JWT |
| `POST` | `/api/ventas/despachos/{id}/preparar/` | Preparar despacho | JWT |
