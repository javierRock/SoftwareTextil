## Módulo Usuarios y Autenticación
**Responsable:** Gutierrez Castilla, Carlos Enrique  
**Colección Postman:** SoftwareTextil - Usuarios y Autenticación

### Feature: Autenticación
Controlador: `LoginView, RegistroView, PerfilView (/api/auth/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Iniciar sesión con credenciales válidas | que existe el usuario activo «cliente» con rol Cliente y conozco su contraseña *(rol: Anónimo)* | envío POST /api/auth/login/ con {username, password} | el sistema responde HTTP 200, entrega un token de sesión y el rol «Cliente», sin exponer la contraseña |
| Rechazar inicio de sesión con contraseña incorrecta | que existe el usuario «cliente» y uso una contraseña incorrecta *(rol: Anónimo)* | envío POST /api/auth/login/ | el sistema responde HTTP 401 con el mensaje «Credenciales invalidas» y no entrega token |
| Registrar un nuevo cliente | que soy un visitante sin cuenta con datos válidos (username único, email válido, contraseña de 8+ caracteres) *(rol: Anónimo)* | envío POST /api/auth/registro/ | el sistema responde HTTP 201, crea el usuario con rol «Cliente» y retorna su id |
| Rechazar registro con username duplicado | que ya existe un usuario con el mismo username *(rol: Anónimo)* | envío POST /api/auth/registro/ con ese username y otro email | el sistema responde HTTP 409 indicando que el username ya existe |
| Rechazar registro con contraseña corta | que un visitante envía una contraseña de menos de 8 caracteres *(rol: Anónimo)* | envío POST /api/auth/registro/ | el sistema responde HTTP 400 con el error de validación en «password» |
| Consultar perfil autenticado | que soy el cliente autenticado con un token válido *(rol: Cliente)* | envío GET /api/auth/perfil/ | el sistema responde HTTP 200 con mis datos y mi rol |
| Rechazar consulta de perfil sin token | que no envío el encabezado Authorization *(rol: Anónimo)* | envío GET /api/auth/perfil/ | el sistema responde HTTP 401 |

### Feature: Gestión de usuarios
Controlador: `UsuarioViewSet (/api/usuarios/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Listar usuarios como administrador | que soy un administrador autenticado *(rol: Administrador)* | envío GET /api/usuarios/ | el sistema responde HTTP 200 con la lista de usuarios sin hashes de contraseña |
| Impedir que un cliente liste usuarios | que soy un cliente autenticado (sin rol Administrador) *(rol: Cliente)* | envío GET /api/usuarios/ | el sistema responde HTTP 403 |
| Crear usuario encargado de inventario | que soy administrador y conozco el id del rol «Encargado de inventario» *(rol: Administrador)* | envío POST /api/usuarios/ con {nombre, email, rol_id, username, password} | el sistema responde HTTP 201 y el usuario queda activo con ese rol |
| Desactivar un usuario | que soy administrador y existe un usuario activo distinto a mí *(rol: Administrador)* | envío POST /api/usuarios/{id}/desactivar/ | el sistema responde HTTP 200 y el usuario queda en estado «inactivo» |
| Impedir que el administrador desactive su propia cuenta | que soy el administrador autenticado *(rol: Administrador)* | envío POST /api/usuarios/{mi_id}/desactivar/ | el sistema responde HTTP 409 «No puedes desactivar tu propia cuenta» |

### Feature: Roles
Controlador: `RolViewSet (/api/roles/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Listar roles del sistema | que soy un administrador autenticado *(rol: Administrador)* | envío GET /api/roles/ | el sistema responde HTTP 200 e incluye los roles Administrador, Cliente y Encargado de inventario |
| Rechazar rol duplicado | que ya existe el rol «Cliente» *(rol: Administrador)* | envío POST /api/roles/ con nombre «Cliente» | el sistema responde HTTP 409 |

## Módulo Catálogo
**Responsable:** Huayhua Perez, Lizzy Arlette  
**Colección Postman:** SoftwareTextil - Catálogo

### Feature: Categorías
Controlador: `CategoriaViewSet (/api/categorias/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Consultar categorías sin autenticación | que soy un visitante anónimo *(rol: Anónimo)* | envío GET /api/categorias/ | el sistema responde HTTP 200 con la lista de categorías |
| Crear categoría como administrador | que soy administrador y tengo un nombre de categoría nuevo *(rol: Administrador)* | envío POST /api/categorias/ con {nombre, descripcion} | el sistema responde HTTP 201 con la categoría creada |
| Impedir que un cliente cree categorías | que soy un cliente autenticado *(rol: Cliente)* | envío POST /api/categorias/ | el sistema responde HTTP 403 |

### Feature: Tipos de producto
Controlador: `TipoProductoViewSet (/api/tipos-producto/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Crear tipo de producto con atributos base | que soy administrador *(rol: Administrador)* | envío POST /api/tipos-producto/ con {nombre, atributos_base} | el sistema responde HTTP 201 y el tipo queda activo |
| Desactivar tipo de producto | que existe un tipo de producto activo *(rol: Administrador)* | envío POST /api/tipos-producto/{id}/desactivar/ | el sistema responde HTTP 200 y el tipo queda inactivo |

### Feature: Prendas
Controlador: `PrendaViewSet (/api/prendas/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Listar prendas publicadas | que soy un visitante anónimo *(rol: Anónimo)* | envío GET /api/prendas/ | el sistema responde HTTP 200 y solo muestra prendas en estado «activa» |
| Buscar prendas por texto | que existen prendas cuyo nombre contiene «Polo» *(rol: Anónimo)* | envío GET /api/prendas/?texto=Polo | el sistema responde HTTP 200 y cada resultado contiene el texto buscado |
| Registrar prenda con tallas | que soy administrador y existe una categoría *(rol: Administrador)* | envío POST /api/prendas/ con {nombre, precio_monto, precio_moneda, categoria_id, tallas} | el sistema responde HTTP 201, crea la prenda y una variante por cada talla |
| Rechazar prenda con precio cero | que soy administrador y envío precio_monto = 0 *(rol: Administrador)* | envío POST /api/prendas/ | el sistema responde HTTP 400 con el error en «precio_monto» |
| Desactivar una prenda | que existe una prenda activa registrada por el administrador *(rol: Administrador)* | envío POST /api/prendas/{id}/desactivar/ | el sistema responde HTTP 200 y la prenda queda «inactiva» |
| Ocultar prenda inactiva al público | que la prenda fue desactivada *(rol: Anónimo)* | un visitante anónimo envía GET /api/prendas/{id}/ | el sistema responde HTTP 404 |

### Feature: Variantes
Controlador: `VarianteViewSet (/api/variantes/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Listar variantes disponibles sin filtros | que existen prendas activas con variantes activas *(rol: Anónimo)* | un visitante envía GET /api/variantes/ sin parámetros | el sistema responde HTTP 200 con las variantes activas (no una lista vacía) |
| Filtrar variantes por prenda | que existe una prenda pública con variantes *(rol: Anónimo)* | envío GET /api/variantes/?prenda_id={id}&activa=true | el sistema responde HTTP 200 y todas las variantes pertenecen a esa prenda |
| Impedir que un cliente cree variantes | que soy un cliente autenticado *(rol: Cliente)* | envío POST /api/variantes/ | el sistema responde HTTP 403 |

## Módulo Inventario
**Responsable:** Condori Pallardel, Alejandro  
**Colección Postman:** SoftwareTextil - Inventario

### Feature: Consulta de stock
Controlador: `StockViewSet (/api/stock/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Listar stock como encargado de inventario | que soy el encargado de inventario autenticado *(rol: Encargado de inventario)* | envío GET /api/stock/ | el sistema responde HTTP 200 y en cada registro cantidad_disponible = cantidad_actual − cantidad_reservada |
| Impedir que un cliente consulte el stock | que soy un cliente autenticado *(rol: Cliente)* | envío GET /api/stock/ | el sistema responde HTTP 403 |
| Consultar un registro de stock | que existe un registro de stock *(rol: Encargado de inventario)* | envío GET /api/stock/{id}/ | el sistema responde HTTP 200 con ese registro |
| Listar variantes bajo stock mínimo | que soy el encargado de inventario *(rol: Encargado de inventario)* | envío GET /api/stock/bajo-minimo/ | el sistema responde HTTP 200 y cada alerta indica cuánto falta para el mínimo |
| Resumen de stock por categoría | que soy el encargado de inventario *(rol: Encargado de inventario)* | envío GET /api/stock/por-categoria/ | el sistema responde HTTP 200 con el total de unidades por categoría |

### Feature: Movimientos de stock
Controlador: `StockViewSet ingresos/salidas/ajustes y MovimientoViewSet (/api/movimientos/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Registrar ingreso de mercadería | que existe stock para una variante y conozco su cantidad actual *(rol: Encargado de inventario)* | envío POST /api/stock/ingresos/ con {variante_id, cantidad: 5, motivo} | el sistema responde HTTP 201, registra un movimiento «ingreso» y la cantidad actual aumenta en 5 |
| Rechazar salida mayor al stock disponible | que la variante tiene menos unidades disponibles que las solicitadas *(rol: Encargado de inventario)* | envío POST /api/stock/salidas/ con cantidad 999999 | el sistema responde HTTP 400 y el stock no cambia |
| Rechazar ingreso con cantidad cero | que envío un ingreso con cantidad 0 *(rol: Encargado de inventario)* | envío POST /api/stock/ingresos/ | el sistema responde HTTP 400 con el error en «cantidad» |
| Ajustar stock por inventario físico | que el conteo físico difiere en +1 unidad de la cantidad registrada *(rol: Encargado de inventario)* | envío POST /api/stock/ajustes/ con {variante_id, nueva_cantidad, motivo} | el sistema responde HTTP 201 y registra un movimiento «ajuste» |
| Rechazar ajuste que no cambia la cantidad | que la nueva cantidad es igual a la cantidad actual *(rol: Encargado de inventario)* | envío POST /api/stock/ajustes/ | el sistema responde HTTP 400 «El ajuste debe modificar la cantidad actual» |
| Consultar historial de movimientos de un stock | que el stock tiene movimientos registrados *(rol: Encargado de inventario)* | envío GET /api/movimientos/?stock_id={id} | el sistema responde HTTP 200 y todos los movimientos pertenecen a ese stock |
| Exigir stock_id al consultar movimientos | que no indico el stock a consultar *(rol: Encargado de inventario)* | envío GET /api/movimientos/ | el sistema responde HTTP 400 |

### Feature: Reportes de inventario
Controlador: `StockViewSet.reporte (/api/stock/reporte/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Descargar reporte de inventario en Excel | que soy el encargado de inventario *(rol: Encargado de inventario)* | envío GET /api/stock/reporte/?formato=xlsx | el sistema responde HTTP 200 con un archivo .xlsx adjunto |
| Rechazar formato de reporte no soportado | que solicito un formato distinto de pdf o xlsx *(rol: Encargado de inventario)* | envío GET /api/stock/reporte/?formato=csv | el sistema responde HTTP 400 |

## Módulo Carrito y Pedidos
**Responsable:** Quispe Suarez, Angelo Josué  
**Colección Postman:** SoftwareTextil - Carrito y Pedidos

### Feature: Carrito de compras
Controlador: `CarritoViewSet (/api/ventas/carritos/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Crear carrito como cliente | que soy un cliente autenticado *(rol: Cliente)* | envío POST /api/ventas/carritos/ | el sistema responde HTTP 201 con un carrito «abierto» y sin ítems |
| Impedir que un administrador cree carritos | que soy administrador (no cliente) *(rol: Administrador)* | envío POST /api/ventas/carritos/ | el sistema responde HTTP 403 |
| Agregar una prenda al carrito | que tengo un carrito abierto y una variante con stock *(rol: Cliente)* | envío POST /api/ventas/carritos/{id}/items/ con {variante_id, cantidad: 2} | el sistema responde HTTP 201, el carrito tiene 1 ítem con cantidad 2 y el precio lo fija el servidor |
| Ignorar el precio enviado por el cliente | que intento agregar la misma prenda enviando precio_monto = 0.01 *(rol: Cliente)* | envío POST /api/ventas/carritos/{id}/items/ | el sistema responde HTTP 201, acumula la cantidad (3) y mantiene el precio del catálogo |
| Rechazar cantidad no positiva | que envío cantidad 0 *(rol: Cliente)* | envío POST /api/ventas/carritos/{id}/items/ | el sistema responde HTTP 400 con código «entrada_invalida» |
| Quitar una prenda del carrito | que el carrito contiene la variante *(rol: Cliente)* | envío DELETE /api/ventas/carritos/{id}/items/ con {variante_id} | el sistema responde HTTP 200 y el carrito queda sin ítems |
| Consultar mi carrito | que tengo un carrito creado *(rol: Cliente)* | envío GET /api/ventas/carritos/{id}/ | el sistema responde HTTP 200 y el carrito me pertenece |

### Feature: Pedidos
Controlador: `PedidoViewSet (/api/ventas/pedidos/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Generar pedido desde el carrito | que mi carrito abierto contiene 1 unidad de una variante con stock *(rol: Cliente)* | envío POST /api/ventas/pedidos/ con {carrito_id} | el sistema responde HTTP 201, el pedido queda «creado» con total = precio × cantidad y el carrito pasa a «convertido» |
| Rechazar pedido desde un carrito ya convertido | que el carrito ya generó un pedido *(rol: Cliente)* | envío POST /api/ventas/pedidos/ con el mismo carrito_id | el sistema responde HTTP 400 |
| Rechazar pedido de un carrito inexistente | que el carrito_id no existe *(rol: Cliente)* | envío POST /api/ventas/pedidos/ | el sistema responde HTTP 404 |
| Listar mis pedidos | que soy un cliente con pedidos *(rol: Cliente)* | envío GET /api/ventas/pedidos/ | el sistema responde HTTP 200 y solo veo mis propios pedidos |
| Impedir que el administrador cancele pedidos de clientes | que soy administrador *(rol: Administrador)* | envío POST /api/ventas/pedidos/{id}/cancelar/ | el sistema responde HTTP 403 |
| Cancelar pedido pendiente de pago | que tengo un pedido en estado «creado» *(rol: Cliente)* | envío POST /api/ventas/pedidos/{id}/cancelar/ | el sistema responde HTTP 200 y el pedido queda «cancelado» (se libera la reserva) |
| Rechazar cancelar un pedido ya cancelado | que el pedido ya fue cancelado *(rol: Cliente)* | envío POST /api/ventas/pedidos/{id}/cancelar/ | el sistema responde HTTP 400 con código «pedido_ya_cancelado» |

## Módulo Pagos
**Responsable:** Peñalva Humire, Javier Alonzo  
**Colección Postman:** SoftwareTextil - Pagos

### Feature: Registro de pagos
Controlador: `PagoViewSet (/api/ventas/pagos/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Rechazar pago con monto distinto al total del pedido | que tengo un pedido «creado» y envío un monto diferente a su total *(rol: Cliente)* | envío POST /api/ventas/pagos/ con {pedido_id, monto: 1.00, metodo: yape, referencia} | el sistema responde HTTP 400 con código «monto_no_coincide_con_pedido» |
| Exigir referencia para pagos con tarjeta | que pago con tarjeta el total exacto pero sin referencia *(rol: Cliente)* | envío POST /api/ventas/pagos/ | el sistema responde HTTP 400 con código «referencia_pago_invalida» |
| Rechazar método de pago no soportado | que intento pagar con un método que el sistema no acepta (bitcoin) *(rol: Cliente)* | envío POST /api/ventas/pagos/ con metodo: bitcoin | el sistema responde HTTP 400 con código «entrada_invalida» en el campo «metodo» |
| Rechazar campos no permitidos en el pago | que envío un campo extra «estado: aprobado» para autoaprobar el pago *(rol: Cliente)* | envío POST /api/ventas/pagos/ | el sistema responde HTTP 400 con código «entrada_invalida» y no registra el pago |
| Registrar pago por Yape | que tengo un pedido «creado» y pago el total exacto con referencia *(rol: Cliente)* | envío POST /api/ventas/pagos/ con {pedido_id, monto, metodo: yape, referencia} | el sistema responde HTTP 201 y el pago queda «pendiente» de aprobación |
| Rechazar un segundo pago del mismo pedido | que el pedido ya tiene un pago registrado *(rol: Cliente)* | envío POST /api/ventas/pagos/ nuevamente | el sistema responde HTTP 409 con código «pago_pedido_duplicado» |
| Listar mis pagos con paginación | que soy un cliente con pagos registrados *(rol: Cliente)* | envío GET /api/ventas/pagos/?pagina=1&tamano=5 | el sistema responde HTTP 200 con como máximo 5 resultados y el total |
| Consultar mi pago | que registré un pago *(rol: Cliente)* | envío GET /api/ventas/pagos/{id}/ | el sistema responde HTTP 200 con el pago, su método y su estado |

### Feature: Aprobación de pagos
Controlador: `PagoViewSet.aprobar / rechazar (/api/ventas/pagos/{id}/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Impedir que un cliente apruebe pagos | que soy el cliente dueño del pago *(rol: Cliente)* | envío POST /api/ventas/pagos/{id}/aprobar/ | el sistema responde HTTP 403 |
| Aprobar pago como administrador | que soy administrador y existe un pago «pendiente» *(rol: Administrador)* | envío POST /api/ventas/pagos/{id}/aprobar/ | el sistema responde HTTP 200, el pago queda «aprobado» y el pedido pasa a «pagado» |
| Rechazar reprocesar un pago ya aprobado | que el pago ya fue aprobado *(rol: Administrador)* | envío POST /api/ventas/pagos/{id}/rechazar/ | el sistema responde HTTP 409 con código «pago_ya_procesado» |

## Módulo Despachos
**Responsable:** Gamma, Fernando  
**Colección Postman:** SoftwareTextil - Despachos

### Feature: Despachos
Controlador: `DespachoViewSet (/api/ventas/despachos/)`

| Escenario | Dado (Given) | Cuando (When) | Entonces (Then) |
|---|---|---|---|
| Rechazar despacho de un pedido no pagado | que el cliente tiene un pedido en estado «creado» (sin pago aprobado) *(rol: Encargado de inventario)* | envío POST /api/ventas/despachos/ con {pedido_id, direccion_entrega} | el sistema responde HTTP 400 con código «pedido_no_pagado» |
| Impedir que un cliente programe despachos | que soy un cliente autenticado *(rol: Cliente)* | envío POST /api/ventas/despachos/ | el sistema responde HTTP 403 |
| Programar despacho de un pedido pagado | que soy el encargado de inventario y el pago del pedido fue aprobado (pedido «pagado») *(rol: Encargado de inventario)* | envío POST /api/ventas/despachos/ con {pedido_id, direccion_entrega} | el sistema responde HTTP 201 y el despacho queda «pendiente» |
| Rechazar un segundo despacho para el mismo pedido | que el pedido ya tiene un despacho programado *(rol: Encargado de inventario)* | envío POST /api/ventas/despachos/ con el mismo pedido_id | el sistema responde HTTP 409 |
| Consultar un despacho | que existe un despacho programado *(rol: Encargado de inventario)* | envío GET /api/ventas/despachos/{id}/ | el sistema responde HTTP 200 con el despacho, su pedido y su dirección de entrega |
| Rechazar confirmar un despacho sin preparar | que el despacho sigue «pendiente» (no fue preparado) *(rol: Encargado de inventario)* | envío POST /api/ventas/despachos/{id}/confirmar/ con la guía de remisión | el sistema responde HTTP 400 con código «despacho_no_preparado» |
| Preparar despacho | que existe un despacho «pendiente» *(rol: Encargado de inventario)* | envío POST /api/ventas/despachos/{id}/preparar/ | el sistema responde HTTP 200, el despacho queda «preparado» y registra al responsable |
| Confirmar despacho con guía de remisión | que el despacho está «preparado» y tengo una guía de remisión única *(rol: Encargado de inventario)* | envío POST /api/ventas/despachos/{id}/confirmar/ con {serie, numero, transportista} | el sistema responde HTTP 200 y el despacho queda «confirmado» |
| Rechazar cancelar un despacho confirmado | que el despacho ya fue confirmado *(rol: Encargado de inventario)* | envío POST /api/ventas/despachos/{id}/cancelar/ | el sistema responde HTTP 409 con código «despacho_confirmado» |
| Listar despachos como administrador | que soy administrador y existen despachos registrados *(rol: Administrador)* | envío GET /api/ventas/despachos/ | el sistema responde HTTP 200 e incluye el despacho confirmado |
