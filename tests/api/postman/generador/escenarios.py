"""Especificaciones BDD de las APIs de SoftwareTextil (fuente única).

Cada escenario genera una request Postman (GIVEN en Pre-request, WHEN en la
petición y THEN en Post-response) y una fila de la tabla de especificaciones.
"""

import uuid


def t(desc, cuerpo):
    """Un pm.test con descripción en lenguaje natural."""
    return f'pm.test("{desc}", function () {{\n{cuerpo}\n}});'


def status(code):
    return t(f"Entonces el sistema responde HTTP {code}",
             f"    pm.response.to.have.status({code});")


JSON = "const json = pm.response.json();"

# ---------------------------------------------------------------------------
# Fragmentos GIVEN reutilizables (Pre-request)
# ---------------------------------------------------------------------------

GIVEN_VARIANTE_DISPONIBLE = """\
// GIVEN: una variante activa con stock disponible en el catálogo
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/variantes/?activa=true', method: 'GET' }, (err, res) => {
    const variantes = res.json().filter(v => (v.stock_disponible || 0) > 0);
    variantes.sort((a, b) => b.stock_disponible - a.stock_disponible);
    pm.collectionVariables.set('variante_id', variantes[0].id);
    pm.collectionVariables.set('variante_precio', variantes[0].precio_efectivo);
});"""

GIVEN_PEDIDO_CREADO = """\
// GIVEN: el cliente tiene un pedido recién generado desde su carrito
const base = pm.variables.get('base_url');
const auth = { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_cliente') };
const post = (path, body, cb) => pm.sendRequest({ url: base + path, method: 'POST', header: auth, body: { mode: 'raw', raw: JSON.stringify(body) } }, (e, r) => cb(r.json()));
pm.sendRequest({ url: base + '/api/variantes/?activa=true', method: 'GET' }, (err, res) => {
    const variantes = res.json().filter(v => (v.stock_disponible || 0) > 0);
    variantes.sort((a, b) => b.stock_disponible - a.stock_disponible);
    post('/api/ventas/carritos/', {}, carrito => {
        post('/api/ventas/carritos/' + carrito.id + '/items/', { variante_id: variantes[0].id, cantidad: 1 }, () => {
            post('/api/ventas/pedidos/', { carrito_id: carrito.id }, pedido => {
                pm.collectionVariables.set('pedido_id', pedido.id);
                pm.collectionVariables.set('pedido_total', pedido.total_monto);
            });
        });
    });
});"""

GIVEN_PEDIDO_PAGADO = """\
// GIVEN: el cliente pagó el pedido por Yape y el administrador aprobó el pago
const base = pm.variables.get('base_url');
const h = token => ({ 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + pm.collectionVariables.get(token) });
const pago = { pedido_id: pm.collectionVariables.get('pedido_id'), monto: pm.collectionVariables.get('pedido_total'), metodo: 'yape', referencia: 'YP-' + Date.now() };
pm.sendRequest({ url: base + '/api/ventas/pagos/', method: 'POST', header: h('token_cliente'), body: { mode: 'raw', raw: JSON.stringify(pago) } }, (err, res) => {
    pm.sendRequest({ url: base + '/api/ventas/pagos/' + res.json().id + '/aprobar/', method: 'POST', header: h('token_admin') }, () => {});
});"""

GIVEN_STOCK = """\
// GIVEN: un registro de stock existente y su cantidad actual
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/stock/', method: 'GET',
    header: { 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_inventario') } }, (err, res) => {
    const stocks = res.json().sort((a, b) => b.cantidad_disponible - a.cantidad_disponible);
    pm.collectionVariables.set('stock_id', stocks[0].id);
    pm.collectionVariables.set('stock_variante_id', stocks[0].variante_id);
    pm.collectionVariables.set('stock_actual', stocks[0].cantidad_actual);
});"""

# ---------------------------------------------------------------------------
# Módulos (colección) -> Features (carpeta) -> Escenarios (request)
# ---------------------------------------------------------------------------

MODULOS = [
    # =====================================================================
    {
        "coleccion": "SoftwareTextil - Usuarios y Autenticación",
        "archivo": "01_usuarios",
        "responsable": "Gutierrez Castilla, Carlos Enrique",
        "descripcion": "Módulo de autenticación, perfil, usuarios y roles (apps/usuarios).",
        "features": [
            {
                "nombre": "Feature: Autenticación",
                "controlador": "LoginView, RegistroView, PerfilView (/api/auth/)",
                "escenarios": [
                    {
                        "nombre": "Iniciar sesión con credenciales válidas",
                        "dado": "que existe el usuario activo «cliente» con rol Cliente y conozco su contraseña",
                        "cuando": "envío POST /api/auth/login/ con {username, password}",
                        "entonces": "el sistema responde HTTP 200, entrega un token de sesión y el rol «Cliente», sin exponer la contraseña",
                        "metodo": "POST", "path": "/api/auth/login/", "rol": None,
                        "body": {"username": "cliente", "password": "{{demo_password}}"},
                        "tests": [
                            status(200),
                            t("Y se entrega un token de sesión", f"    {JSON}\n    pm.expect(json.token).to.be.a('string').and.to.have.length.above(20);"),
                            t("Y el token es un JWT firmado con su token de renovación", f"    {JSON}\n    pm.expect(json.access.split('.')).to.have.lengthOf(3);\n    const claims = JSON.parse(atob(json.access.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));\n    pm.expect(claims.rol).to.eql('Cliente');\n    pm.expect(json.refresh).to.be.a('string').and.not.empty;"),
                            t("Y el usuario tiene el rol Cliente", f"    {JSON}\n    pm.expect(json.rol).to.eql('Cliente');"),
                            t("Y la respuesta no expone la contraseña", f"    {JSON}\n    pm.expect(json).to.not.have.property('password');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar inicio de sesión con contraseña incorrecta",
                        "dado": "que existe el usuario «cliente» y uso una contraseña incorrecta",
                        "cuando": "envío POST /api/auth/login/",
                        "entonces": "el sistema responde HTTP 401 con el mensaje «Credenciales invalidas» y no entrega token",
                        "metodo": "POST", "path": "/api/auth/login/", "rol": None,
                        "body": {"username": "cliente", "password": "incorrecta123"},
                        "tests": [
                            status(401),
                            t("Y se informa que las credenciales son inválidas", f"    {JSON}\n    pm.expect(json.error).to.eql('Credenciales invalidas');"),
                            t("Y no se entrega token", f"    {JSON}\n    pm.expect(json).to.not.have.property('token');"),
                        ],
                    },
                    {
                        "nombre": "Registrar un nuevo cliente",
                        "dado": "que soy un visitante sin cuenta con datos válidos (username único, email válido, contraseña de 8+ caracteres)",
                        "cuando": "envío POST /api/auth/registro/",
                        "entonces": "el sistema responde HTTP 201, crea el usuario con rol «Cliente» y retorna su id",
                        "metodo": "POST", "path": "/api/auth/registro/", "rol": None,
                        "pre": "// GIVEN: un username que aún no existe\npm.collectionVariables.set('nuevo_username', 'bdd_' + Date.now());",
                        "body": {"nombre": "Cliente BDD", "email": "{{nuevo_username}}@correo.pe",
                                 "username": "{{nuevo_username}}", "password": "ClaveSegura2026"},
                        "tests": [
                            status(201),
                            t("Y el usuario se registra con rol Cliente", f"    {JSON}\n    pm.expect(json.rol).to.eql('Cliente');\n    pm.expect(json.username).to.eql(pm.collectionVariables.get('nuevo_username'));"),
                            t("Y se retorna el id generado", f"    {JSON}\n    pm.expect(json.id).to.be.a('string').and.not.be.empty;"),
                        ],
                    },
                    {
                        "nombre": "Rechazar registro con username duplicado",
                        "dado": "que ya existe un usuario con el mismo username",
                        "cuando": "envío POST /api/auth/registro/ con ese username y otro email",
                        "entonces": "el sistema responde HTTP 409 indicando que el username ya existe",
                        "metodo": "POST", "path": "/api/auth/registro/", "rol": None,
                        "body": {"nombre": "Cliente BDD", "email": "otro_{{nuevo_username}}@correo.pe",
                                 "username": "{{nuevo_username}}", "password": "ClaveSegura2026"},
                        "tests": [
                            status(409),
                            t("Y se informa que el username está duplicado", f"    {JSON}\n    pm.expect(json.error).to.include('username');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar registro con contraseña corta",
                        "dado": "que un visitante envía una contraseña de menos de 8 caracteres",
                        "cuando": "envío POST /api/auth/registro/",
                        "entonces": "el sistema responde HTTP 400 con el error de validación en «password»",
                        "metodo": "POST", "path": "/api/auth/registro/", "rol": None,
                        "body": {"nombre": "Corto", "email": "corto@correo.pe", "username": "corto_bdd", "password": "123"},
                        "tests": [
                            status(400),
                            t("Y el error se reporta en el campo password", f"    {JSON}\n    pm.expect(json).to.have.property('password');"),
                        ],
                    },
                    {
                        "nombre": "Consultar perfil autenticado",
                        "dado": "que soy el cliente autenticado con un token válido",
                        "cuando": "envío GET /api/auth/perfil/",
                        "entonces": "el sistema responde HTTP 200 con mis datos y mi rol",
                        "metodo": "GET", "path": "/api/auth/perfil/", "rol": "cliente",
                        "tests": [
                            status(200),
                            t("Y retorna los datos del usuario autenticado", f"    {JSON}\n    pm.expect(json.username).to.eql('cliente');\n    pm.expect(json.rol_nombre).to.eql('Cliente');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar consulta de perfil sin token",
                        "dado": "que no envío el encabezado Authorization",
                        "cuando": "envío GET /api/auth/perfil/",
                        "entonces": "el sistema responde HTTP 401",
                        "metodo": "GET", "path": "/api/auth/perfil/", "rol": None,
                        "tests": [status(401)],
                    },
                ],
            },
            {
                "nombre": "Feature: Gestión de usuarios",
                "controlador": "UsuarioViewSet (/api/usuarios/)",
                "escenarios": [
                    {
                        "nombre": "Listar usuarios como administrador",
                        "dado": "que soy un administrador autenticado",
                        "cuando": "envío GET /api/usuarios/",
                        "entonces": "el sistema responde HTTP 200 con la lista de usuarios sin hashes de contraseña",
                        "metodo": "GET", "path": "/api/usuarios/", "rol": "admin",
                        "tests": [
                            status(200),
                            t("Y retorna una lista no vacía de usuarios", f"    {JSON}\n    pm.expect(json).to.be.an('array').that.is.not.empty;"),
                            t("Y ningún usuario expone su contraseña", f"    {JSON}\n    json.forEach(u => pm.expect(u).to.not.have.any.keys('password', 'password_hash'));"),
                        ],
                    },
                    {
                        "nombre": "Impedir que un cliente liste usuarios",
                        "dado": "que soy un cliente autenticado (sin rol Administrador)",
                        "cuando": "envío GET /api/usuarios/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "GET", "path": "/api/usuarios/", "rol": "cliente",
                        "tests": [status(403)],
                    },
                    {
                        "nombre": "Crear usuario encargado de inventario",
                        "dado": "que soy administrador y conozco el id del rol «Encargado de inventario»",
                        "cuando": "envío POST /api/usuarios/ con {nombre, email, rol_id, username, password}",
                        "entonces": "el sistema responde HTTP 201 y el usuario queda activo con ese rol",
                        "metodo": "POST", "path": "/api/usuarios/", "rol": "admin",
                        "pre": """\
// GIVEN: el id del rol «Encargado de inventario» y un username nuevo
pm.collectionVariables.set('nuevo_staff', 'staff_' + Date.now());
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/roles/', method: 'GET',
    header: { 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_admin') } }, (err, res) => {
    const rol = res.json().find(r => r.nombre === 'Encargado de inventario');
    pm.collectionVariables.set('rol_inventario_id', rol.id);
});""",
                        "body": {"nombre": "Almacenero BDD", "email": "{{nuevo_staff}}@zuren.pe",
                                 "rol_id": "{{rol_inventario_id}}", "username": "{{nuevo_staff}}", "password": "ClaveSegura2026"},
                        "tests": [
                            status(201),
                            t("Y el usuario queda activo con el rol asignado", f"    {JSON}\n    pm.expect(json.estado).to.eql('activo');\n    pm.expect(json.rol_nombre).to.eql('Encargado de inventario');\n    pm.collectionVariables.set('nuevo_staff_id', json.id);"),
                        ],
                    },
                    {
                        "nombre": "Desactivar un usuario",
                        "dado": "que soy administrador y existe un usuario activo distinto a mí",
                        "cuando": "envío POST /api/usuarios/{id}/desactivar/",
                        "entonces": "el sistema responde HTTP 200 y el usuario queda en estado «inactivo»",
                        "metodo": "POST", "path": "/api/usuarios/{{nuevo_staff_id}}/desactivar/", "rol": "admin",
                        "tests": [
                            status(200),
                            t("Y se confirma la desactivación", f"    {JSON}\n    pm.expect(json.mensaje).to.eql('Usuario desactivado');"),
                            """\
// AND el usuario consultado figura como inactivo
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/usuarios/' + pm.collectionVariables.get('nuevo_staff_id') + '/', method: 'GET',
    header: { 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_admin') } }, (err, res) => {
    pm.test('Y el usuario queda en estado inactivo', () => pm.expect(res.json().estado).to.eql('inactivo'));
});""",
                        ],
                    },
                    {
                        "nombre": "Impedir que el administrador desactive su propia cuenta",
                        "dado": "que soy el administrador autenticado",
                        "cuando": "envío POST /api/usuarios/{mi_id}/desactivar/",
                        "entonces": "el sistema responde HTTP 409 «No puedes desactivar tu propia cuenta»",
                        "metodo": "POST", "path": "/api/usuarios/{{admin_id}}/desactivar/", "rol": "admin",
                        "tests": [
                            status(409),
                            t("Y se explica que no puede desactivarse a sí mismo", f"    {JSON}\n    pm.expect(json.error).to.include('propia cuenta');"),
                        ],
                    },
                ],
            },
            {
                "nombre": "Feature: Roles",
                "controlador": "RolViewSet (/api/roles/)",
                "escenarios": [
                    {
                        "nombre": "Listar roles del sistema",
                        "dado": "que soy un administrador autenticado",
                        "cuando": "envío GET /api/roles/",
                        "entonces": "el sistema responde HTTP 200 e incluye los roles Administrador, Cliente y Encargado de inventario",
                        "metodo": "GET", "path": "/api/roles/", "rol": "admin",
                        "tests": [
                            status(200),
                            t("Y existen los tres roles del negocio", f"    {JSON}\n    const nombres = json.map(r => r.nombre);\n    pm.expect(nombres).to.include.members(['Administrador', 'Cliente', 'Encargado de inventario']);"),
                        ],
                    },
                    {
                        "nombre": "Rechazar rol duplicado",
                        "dado": "que ya existe el rol «Cliente»",
                        "cuando": "envío POST /api/roles/ con nombre «Cliente»",
                        "entonces": "el sistema responde HTTP 409",
                        "metodo": "POST", "path": "/api/roles/", "rol": "admin",
                        "body": {"nombre": "Cliente", "descripcion": "Duplicado"},
                        "tests": [status(409)],
                    },
                ],
            },
        ],
    },
    # =====================================================================
    {
        "coleccion": "SoftwareTextil - Catálogo",
        "archivo": "02_catalogo",
        "responsable": "Huayhua Perez, Lizzy Arlette",
        "descripcion": "Módulo de catálogo: categorías, tipos de producto, prendas y variantes (apps/catalogo).",
        "features": [
            {
                "nombre": "Feature: Categorías",
                "controlador": "CategoriaViewSet (/api/categorias/)",
                "escenarios": [
                    {
                        "nombre": "Consultar categorías sin autenticación",
                        "dado": "que soy un visitante anónimo",
                        "cuando": "envío GET /api/categorias/",
                        "entonces": "el sistema responde HTTP 200 con la lista de categorías",
                        "metodo": "GET", "path": "/api/categorias/", "rol": None,
                        "tests": [
                            status(200),
                            t("Y retorna al menos una categoría con id y nombre", f"    {JSON}\n    pm.expect(json).to.be.an('array').that.is.not.empty;\n    pm.expect(json[0]).to.include.keys('id', 'nombre');\n    pm.collectionVariables.set('categoria_id', json[0].id);"),
                        ],
                    },
                    {
                        "nombre": "Crear categoría como administrador",
                        "dado": "que soy administrador y tengo un nombre de categoría nuevo",
                        "cuando": "envío POST /api/categorias/ con {nombre, descripcion}",
                        "entonces": "el sistema responde HTTP 201 con la categoría creada",
                        "metodo": "POST", "path": "/api/categorias/", "rol": "admin",
                        "pre": "// GIVEN: un nombre de categoría único\npm.collectionVariables.set('categoria_nombre', 'Categoria BDD ' + Date.now());",
                        "body": {"nombre": "{{categoria_nombre}}", "descripcion": "Creada desde Postman (BDD)"},
                        "tests": [
                            status(201),
                            t("Y la categoría se crea con el nombre enviado", f"    {JSON}\n    pm.expect(json.nombre).to.eql(pm.collectionVariables.get('categoria_nombre'));\n    pm.expect(json.id).to.be.a('string');"),
                        ],
                    },
                    {
                        "nombre": "Impedir que un cliente cree categorías",
                        "dado": "que soy un cliente autenticado",
                        "cuando": "envío POST /api/categorias/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "POST", "path": "/api/categorias/", "rol": "cliente",
                        "body": {"nombre": "No permitida", "descripcion": ""},
                        "tests": [status(403)],
                    },
                ],
            },
            {
                "nombre": "Feature: Tipos de producto",
                "controlador": "TipoProductoViewSet (/api/tipos-producto/)",
                "escenarios": [
                    {
                        "nombre": "Crear tipo de producto con atributos base",
                        "dado": "que soy administrador",
                        "cuando": "envío POST /api/tipos-producto/ con {nombre, atributos_base}",
                        "entonces": "el sistema responde HTTP 201 y el tipo queda activo",
                        "metodo": "POST", "path": "/api/tipos-producto/", "rol": "admin",
                        "pre": "pm.collectionVariables.set('tipo_nombre', 'Tipo BDD ' + Date.now());",
                        "body": {"nombre": "{{tipo_nombre}}", "atributos_base": {"material": "algodon", "temporada": "verano"}},
                        "tests": [
                            status(201),
                            t("Y el tipo de producto queda activo con sus atributos", f"    {JSON}\n    pm.expect(json.activo).to.be.true;\n    pm.expect(json.atributos_base).to.have.property('material', 'algodon');\n    pm.collectionVariables.set('tipo_id', json.id);"),
                        ],
                    },
                    {
                        "nombre": "Desactivar tipo de producto",
                        "dado": "que existe un tipo de producto activo",
                        "cuando": "envío POST /api/tipos-producto/{id}/desactivar/",
                        "entonces": "el sistema responde HTTP 200 y el tipo queda inactivo",
                        "metodo": "POST", "path": "/api/tipos-producto/{{tipo_id}}/desactivar/", "rol": "admin",
                        "tests": [
                            status(200),
                            t("Y el tipo queda inactivo", f"    {JSON}\n    pm.expect(json.activo).to.be.false;"),
                        ],
                    },
                ],
            },
            {
                "nombre": "Feature: Prendas",
                "controlador": "PrendaViewSet (/api/prendas/)",
                "escenarios": [
                    {
                        "nombre": "Listar prendas publicadas",
                        "dado": "que soy un visitante anónimo",
                        "cuando": "envío GET /api/prendas/",
                        "entonces": "el sistema responde HTTP 200 y solo muestra prendas en estado «activa»",
                        "metodo": "GET", "path": "/api/prendas/", "rol": None,
                        "tests": [
                            status(200),
                            t("Y todas las prendas visibles están activas", f"    {JSON}\n    pm.expect(json).to.be.an('array').that.is.not.empty;\n    json.forEach(p => pm.expect(p.estado).to.eql('activa'));"),
                        ],
                    },
                    {
                        "nombre": "Buscar prendas por texto",
                        "dado": "que existen prendas cuyo nombre contiene «Polo»",
                        "cuando": "envío GET /api/prendas/?texto=Polo",
                        "entonces": "el sistema responde HTTP 200 y cada resultado contiene el texto buscado",
                        "metodo": "GET", "path": "/api/prendas/", "query": {"texto": "Polo"}, "rol": None,
                        "tests": [
                            status(200),
                            t("Y cada prenda coincide con el texto buscado", f"    {JSON}\n    pm.expect(json).to.not.be.empty;\n    json.forEach(p => pm.expect((p.nombre + ' ' + p.descripcion).toLowerCase()).to.include('polo'));"),
                        ],
                    },
                    {
                        "nombre": "Registrar prenda con tallas",
                        "dado": "que soy administrador y existe una categoría",
                        "cuando": "envío POST /api/prendas/ con {nombre, precio_monto, precio_moneda, categoria_id, tallas}",
                        "entonces": "el sistema responde HTTP 201, crea la prenda y una variante por cada talla",
                        "metodo": "POST", "path": "/api/prendas/", "rol": "admin",
                        "pre": """\
// GIVEN: una categoría existente
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/categorias/', method: 'GET' }, (err, res) => {
    pm.collectionVariables.set('categoria_id', res.json()[0].id);
});""",
                        "body": {"nombre": "Casaca BDD", "descripcion": "Prenda registrada desde Postman",
                                 "precio_monto": "129.90", "precio_moneda": "PEN",
                                 "categoria_id": "{{categoria_id}}", "tallas": ["S", "M"]},
                        "tests": [
                            status(201),
                            t("Y la prenda conserva el precio enviado", f"    {JSON}\n    pm.expect(json.precio_monto).to.eql('129.90');\n    pm.expect(json.precio_moneda).to.eql('PEN');"),
                            t("Y se crea una variante por talla", f"    {JSON}\n    pm.expect(json.tallas).to.have.members(['S', 'M']);\n    pm.collectionVariables.set('prenda_id', json.id);"),
                        ],
                    },
                    {
                        "nombre": "Rechazar prenda con precio cero",
                        "dado": "que soy administrador y envío precio_monto = 0",
                        "cuando": "envío POST /api/prendas/",
                        "entonces": "el sistema responde HTTP 400 con el error en «precio_monto»",
                        "metodo": "POST", "path": "/api/prendas/", "rol": "admin",
                        "body": {"nombre": "Gratis", "precio_monto": "0", "categoria_id": "{{categoria_id}}"},
                        "tests": [
                            status(400),
                            t("Y el error se reporta en precio_monto", f"    {JSON}\n    pm.expect(json).to.have.property('precio_monto');"),
                        ],
                    },
                    {
                        "nombre": "Desactivar una prenda",
                        "dado": "que existe una prenda activa registrada por el administrador",
                        "cuando": "envío POST /api/prendas/{id}/desactivar/",
                        "entonces": "el sistema responde HTTP 200 y la prenda queda «inactiva»",
                        "metodo": "POST", "path": "/api/prendas/{{prenda_id}}/desactivar/", "rol": "admin",
                        "tests": [
                            status(200),
                            t("Y la prenda queda inactiva", f"    {JSON}\n    pm.expect(json.estado).to.eql('inactiva');"),
                        ],
                    },
                    {
                        "nombre": "Ocultar prenda inactiva al público",
                        "dado": "que la prenda fue desactivada",
                        "cuando": "un visitante anónimo envía GET /api/prendas/{id}/",
                        "entonces": "el sistema responde HTTP 404",
                        "metodo": "GET", "path": "/api/prendas/{{prenda_id}}/", "rol": None,
                        "tests": [status(404)],
                    },
                ],
            },
            {
                "nombre": "Feature: Variantes",
                "controlador": "VarianteViewSet (/api/variantes/)",
                "escenarios": [
                    {
                        "nombre": "Listar variantes disponibles sin filtros",
                        "dado": "que existen prendas activas con variantes activas",
                        "cuando": "un visitante envía GET /api/variantes/ sin parámetros",
                        "entonces": "el sistema responde HTTP 200 con las variantes activas (no una lista vacía)",
                        "metodo": "GET", "path": "/api/variantes/", "rol": None,
                        "tests": [
                            status(200),
                            t("Y retorna las variantes activas del catálogo", f"    {JSON}\n    pm.expect(json, 'sin filtros no debe aplicarse activa=false').to.be.an('array').that.is.not.empty;\n    json.forEach(v => pm.expect(v.activa).to.be.true);"),
                        ],
                    },
                    {
                        "nombre": "Filtrar variantes por prenda",
                        "dado": "que existe una prenda pública con variantes",
                        "cuando": "envío GET /api/variantes/?prenda_id={id}&activa=true",
                        "entonces": "el sistema responde HTTP 200 y todas las variantes pertenecen a esa prenda",
                        "metodo": "GET", "path": "/api/variantes/", "query": {"prenda_id": "{{prenda_publica_id}}", "activa": "true"}, "rol": None,
                        "pre": """\
// GIVEN: una prenda pública
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/prendas/', method: 'GET' }, (err, res) => {
    pm.collectionVariables.set('prenda_publica_id', res.json()[0].id);
});""",
                        "tests": [
                            status(200),
                            t("Y todas las variantes pertenecen a la prenda consultada", f"    {JSON}\n    pm.expect(json).to.not.be.empty;\n    json.forEach(v => pm.expect(v.prenda_id).to.eql(pm.collectionVariables.get('prenda_publica_id')));"),
                            t("Y cada variante informa precio efectivo y stock disponible", f"    {JSON}\n    json.forEach(v => pm.expect(v).to.include.keys('sku', 'precio_efectivo', 'stock_disponible'));"),
                        ],
                    },
                    {
                        "nombre": "Impedir que un cliente cree variantes",
                        "dado": "que soy un cliente autenticado",
                        "cuando": "envío POST /api/variantes/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "POST", "path": "/api/variantes/", "rol": "cliente",
                        "body": {"prenda_id": "{{prenda_publica_id}}", "sku": "NO-PERMITIDO", "talla": "XL", "color": "Negro"},
                        "tests": [status(403)],
                    },
                ],
            },
        ],
    },
    # =====================================================================
    {
        "coleccion": "SoftwareTextil - Inventario",
        "archivo": "03_inventario",
        "responsable": "Condori Pallardel, Alejandro",
        "descripcion": "Módulo de inventario: stock por variante, movimientos y reportes (apps/inventario).",
        "features": [
            {
                "nombre": "Feature: Consulta de stock",
                "controlador": "StockViewSet (/api/stock/)",
                "escenarios": [
                    {
                        "nombre": "Listar stock como encargado de inventario",
                        "dado": "que soy el encargado de inventario autenticado",
                        "cuando": "envío GET /api/stock/",
                        "entonces": "el sistema responde HTTP 200 y en cada registro cantidad_disponible = cantidad_actual − cantidad_reservada",
                        "metodo": "GET", "path": "/api/stock/", "rol": "inventario",
                        "tests": [
                            status(200),
                            t("Y el disponible es actual menos reservado", f"    {JSON}\n    pm.expect(json).to.not.be.empty;\n    json.forEach(s => pm.expect(s.cantidad_disponible).to.eql(s.cantidad_actual - s.cantidad_reservada));\n    pm.collectionVariables.set('stock_id', json[0].id);"),
                        ],
                    },
                    {
                        "nombre": "Impedir que un cliente consulte el stock",
                        "dado": "que soy un cliente autenticado",
                        "cuando": "envío GET /api/stock/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "GET", "path": "/api/stock/", "rol": "cliente",
                        "tests": [status(403)],
                    },
                    {
                        "nombre": "Consultar un registro de stock",
                        "dado": "que existe un registro de stock",
                        "cuando": "envío GET /api/stock/{id}/",
                        "entonces": "el sistema responde HTTP 200 con ese registro",
                        "metodo": "GET", "path": "/api/stock/{{stock_id}}/", "rol": "inventario",
                        "tests": [
                            status(200),
                            t("Y retorna el stock solicitado", f"    {JSON}\n    pm.expect(json.id).to.eql(pm.collectionVariables.get('stock_id'));"),
                        ],
                    },
                    {
                        "nombre": "Listar variantes bajo stock mínimo",
                        "dado": "que soy el encargado de inventario",
                        "cuando": "envío GET /api/stock/bajo-minimo/",
                        "entonces": "el sistema responde HTTP 200 y cada alerta indica cuánto falta para el mínimo",
                        "metodo": "GET", "path": "/api/stock/bajo-minimo/", "rol": "inventario",
                        "tests": [
                            status(200),
                            t("Y cada variante reporta un faltante positivo", f"    {JSON}\n    pm.expect(json).to.be.an('array');\n    json.forEach(a => pm.expect(a.faltante).to.be.above(0));"),
                        ],
                    },
                    {
                        "nombre": "Resumen de stock por categoría",
                        "dado": "que soy el encargado de inventario",
                        "cuando": "envío GET /api/stock/por-categoria/",
                        "entonces": "el sistema responde HTTP 200 con el total de unidades por categoría",
                        "metodo": "GET", "path": "/api/stock/por-categoria/", "rol": "inventario",
                        "tests": [
                            status(200),
                            t("Y cada categoría informa su cantidad total", f"    {JSON}\n    pm.expect(json).to.not.be.empty;\n    json.forEach(c => pm.expect(c.cantidad_total).to.be.a('number'));"),
                        ],
                    },
                ],
            },
            {
                "nombre": "Feature: Movimientos de stock",
                "controlador": "StockViewSet ingresos/salidas/ajustes y MovimientoViewSet (/api/movimientos/)",
                "escenarios": [
                    {
                        "nombre": "Registrar ingreso de mercadería",
                        "dado": "que existe stock para una variante y conozco su cantidad actual",
                        "cuando": "envío POST /api/stock/ingresos/ con {variante_id, cantidad: 5, motivo}",
                        "entonces": "el sistema responde HTTP 201, registra un movimiento «ingreso» y la cantidad actual aumenta en 5",
                        "metodo": "POST", "path": "/api/stock/ingresos/", "rol": "inventario",
                        "pre": GIVEN_STOCK,
                        "body": {"variante_id": "{{stock_variante_id}}", "cantidad": 5, "motivo": "Compra a proveedor (BDD)"},
                        "tests": [
                            status(201),
                            t("Y se registra un movimiento de tipo ingreso", f"    {JSON}\n    pm.expect(json.tipo).to.eql('ingreso');\n    pm.expect(json.cantidad).to.eql(5);"),
                            """\
// AND el stock actual aumentó en 5 unidades
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/stock/' + pm.collectionVariables.get('stock_id') + '/', method: 'GET',
    header: { 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_inventario') } }, (err, res) => {
    pm.test('Y la cantidad actual aumenta en 5', () =>
        pm.expect(res.json().cantidad_actual).to.eql(Number(pm.collectionVariables.get('stock_actual')) + 5));
});""",
                        ],
                    },
                    {
                        "nombre": "Rechazar salida mayor al stock disponible",
                        "dado": "que la variante tiene menos unidades disponibles que las solicitadas",
                        "cuando": "envío POST /api/stock/salidas/ con cantidad 999999",
                        "entonces": "el sistema responde HTTP 400 y el stock no cambia",
                        "metodo": "POST", "path": "/api/stock/salidas/", "rol": "inventario",
                        "body": {"variante_id": "{{stock_variante_id}}", "cantidad": 999999, "motivo": "Salida imposible (BDD)"},
                        "tests": [
                            status(400),
                            t("Y se explica el motivo del rechazo", f"    {JSON}\n    pm.expect(json.error).to.be.a('string').and.not.be.empty;"),
                        ],
                    },
                    {
                        "nombre": "Rechazar ingreso con cantidad cero",
                        "dado": "que envío un ingreso con cantidad 0",
                        "cuando": "envío POST /api/stock/ingresos/",
                        "entonces": "el sistema responde HTTP 400 con el error en «cantidad»",
                        "metodo": "POST", "path": "/api/stock/ingresos/", "rol": "inventario",
                        "body": {"variante_id": "{{stock_variante_id}}", "cantidad": 0, "motivo": "Cero"},
                        "tests": [
                            status(400),
                            t("Y el error se reporta en cantidad", f"    {JSON}\n    pm.expect(json).to.have.property('cantidad');"),
                        ],
                    },
                    {
                        "nombre": "Ajustar stock por inventario físico",
                        "dado": "que el conteo físico difiere en +1 unidad de la cantidad registrada",
                        "cuando": "envío POST /api/stock/ajustes/ con {variante_id, nueva_cantidad, motivo}",
                        "entonces": "el sistema responde HTTP 201 y registra un movimiento «ajuste»",
                        "metodo": "POST", "path": "/api/stock/ajustes/", "rol": "inventario",
                        "pre": GIVEN_STOCK.replace("pm.collectionVariables.set('stock_actual', stocks[0].cantidad_actual);",
                            "pm.collectionVariables.set('stock_actual', stocks[0].cantidad_actual);\n    // AND el conteo físico arroja una unidad más\n    pm.collectionVariables.set('nueva_cantidad', stocks[0].cantidad_actual + 1);"),
                        "body": {"variante_id": "{{stock_variante_id}}", "nueva_cantidad": "{{nueva_cantidad}}", "motivo": "Conteo físico (BDD)"},
                        "tests": [
                            status(201),
                            t("Y se registra un movimiento de tipo ajuste", f"    {JSON}\n    pm.expect(json.tipo).to.eql('ajuste');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar ajuste que no cambia la cantidad",
                        "dado": "que la nueva cantidad es igual a la cantidad actual",
                        "cuando": "envío POST /api/stock/ajustes/",
                        "entonces": "el sistema responde HTTP 400 «El ajuste debe modificar la cantidad actual»",
                        "metodo": "POST", "path": "/api/stock/ajustes/", "rol": "inventario",
                        "pre": GIVEN_STOCK,
                        "body": {"variante_id": "{{stock_variante_id}}", "nueva_cantidad": "{{stock_actual}}", "motivo": "Sin cambio (BDD)"},
                        "tests": [
                            status(400),
                            t("Y se explica que el ajuste debe modificar la cantidad", f"    {JSON}\n    pm.expect(json.error).to.include('modificar');"),
                        ],
                    },
                    {
                        "nombre": "Consultar historial de movimientos de un stock",
                        "dado": "que el stock tiene movimientos registrados",
                        "cuando": "envío GET /api/movimientos/?stock_id={id}",
                        "entonces": "el sistema responde HTTP 200 y todos los movimientos pertenecen a ese stock",
                        "metodo": "GET", "path": "/api/movimientos/", "query": {"stock_id": "{{stock_id}}"}, "rol": "inventario",
                        "tests": [
                            status(200),
                            t("Y todos los movimientos son del stock consultado", f"    {JSON}\n    pm.expect(json).to.not.be.empty;\n    json.forEach(m => pm.expect(m.stock_id).to.eql(pm.collectionVariables.get('stock_id')));"),
                        ],
                    },
                    {
                        "nombre": "Exigir stock_id al consultar movimientos",
                        "dado": "que no indico el stock a consultar",
                        "cuando": "envío GET /api/movimientos/",
                        "entonces": "el sistema responde HTTP 400",
                        "metodo": "GET", "path": "/api/movimientos/", "rol": "inventario",
                        "tests": [status(400)],
                    },
                ],
            },
            {
                "nombre": "Feature: Reportes de inventario",
                "controlador": "StockViewSet.reporte (/api/stock/reporte/)",
                "escenarios": [
                    {
                        "nombre": "Descargar reporte de inventario en Excel",
                        "dado": "que soy el encargado de inventario",
                        "cuando": "envío GET /api/stock/reporte/?formato=xlsx",
                        "entonces": "el sistema responde HTTP 200 con un archivo .xlsx adjunto",
                        "metodo": "GET", "path": "/api/stock/reporte/", "query": {"formato": "xlsx"}, "rol": "inventario",
                        "tests": [
                            status(200),
                            t("Y el archivo es una hoja de cálculo adjunta", "    pm.expect(pm.response.headers.get('Content-Type')).to.include('spreadsheetml');\n    pm.expect(pm.response.headers.get('Content-Disposition')).to.include('.xlsx');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar formato de reporte no soportado",
                        "dado": "que solicito un formato distinto de pdf o xlsx",
                        "cuando": "envío GET /api/stock/reporte/?formato=csv",
                        "entonces": "el sistema responde HTTP 400",
                        "metodo": "GET", "path": "/api/stock/reporte/", "query": {"formato": "csv"}, "rol": "inventario",
                        "tests": [status(400)],
                    },
                ],
            },
        ],
    },
    # =====================================================================
    {
        "coleccion": "SoftwareTextil - Carrito y Pedidos",
        "archivo": "04_pedidos",
        "responsable": "Quispe Suarez, Angelo Josué",
        "descripcion": "Módulo de ventas: carrito de compras y pedidos (apps/ventas/carrito, apps/ventas/pedidos).",
        "features": [
            {
                "nombre": "Feature: Carrito de compras",
                "controlador": "CarritoViewSet (/api/ventas/carritos/)",
                "escenarios": [
                    {
                        "nombre": "Crear carrito como cliente",
                        "dado": "que soy un cliente autenticado",
                        "cuando": "envío POST /api/ventas/carritos/",
                        "entonces": "el sistema responde HTTP 201 con un carrito «abierto» y sin ítems",
                        "metodo": "POST", "path": "/api/ventas/carritos/", "rol": "cliente", "body": {},
                        "pre": GIVEN_VARIANTE_DISPONIBLE,
                        "tests": [
                            status(201),
                            t("Y el carrito está abierto y vacío", f"    {JSON}\n    pm.expect(json.estado).to.eql('abierto');\n    pm.expect(json.items).to.be.an('array').that.is.empty;\n    pm.collectionVariables.set('carrito_id', json.id);"),
                        ],
                    },
                    {
                        "nombre": "Impedir que un administrador cree carritos",
                        "dado": "que soy administrador (no cliente)",
                        "cuando": "envío POST /api/ventas/carritos/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "POST", "path": "/api/ventas/carritos/", "rol": "admin", "body": {},
                        "tests": [status(403)],
                    },
                    {
                        "nombre": "Agregar una prenda al carrito",
                        "dado": "que tengo un carrito abierto y una variante con stock",
                        "cuando": "envío POST /api/ventas/carritos/{id}/items/ con {variante_id, cantidad: 2}",
                        "entonces": "el sistema responde HTTP 201, el carrito tiene 1 ítem con cantidad 2 y el precio lo fija el servidor",
                        "metodo": "POST", "path": "/api/ventas/carritos/{{carrito_id}}/items/", "rol": "cliente",
                        "body": {"variante_id": "{{variante_id}}", "cantidad": 2},
                        "tests": [
                            status(201),
                            t("Y el carrito contiene la prenda con cantidad 2", f"    {JSON}\n    pm.expect(json.items).to.have.lengthOf(1);\n    pm.expect(json.items[0].variante_id).to.eql(pm.collectionVariables.get('variante_id'));\n    pm.expect(json.items[0].cantidad).to.eql(2);"),
                            t("Y el precio unitario es el del catálogo", f"    {JSON}\n    pm.expect(json.items[0].precio_monto).to.eql(pm.collectionVariables.get('variante_precio'));"),
                        ],
                    },
                    {
                        "nombre": "Ignorar el precio enviado por el cliente",
                        "dado": "que intento agregar la misma prenda enviando precio_monto = 0.01",
                        "cuando": "envío POST /api/ventas/carritos/{id}/items/",
                        "entonces": "el sistema responde HTTP 201, acumula la cantidad (3) y mantiene el precio del catálogo",
                        "metodo": "POST", "path": "/api/ventas/carritos/{{carrito_id}}/items/", "rol": "cliente",
                        "body": {"variante_id": "{{variante_id}}", "cantidad": 1, "precio_monto": "0.01"},
                        "tests": [
                            status(201),
                            t("Y la cantidad se acumula en el mismo ítem", f"    {JSON}\n    pm.expect(json.items).to.have.lengthOf(1);\n    pm.expect(json.items[0].cantidad).to.eql(3);"),
                            t("Y no se acepta el precio manipulado", f"    {JSON}\n    pm.expect(json.items[0].precio_monto).to.not.eql('0.01');\n    pm.expect(json.items[0].precio_monto).to.eql(pm.collectionVariables.get('variante_precio'));"),
                        ],
                    },
                    {
                        "nombre": "Rechazar cantidad no positiva",
                        "dado": "que envío cantidad 0",
                        "cuando": "envío POST /api/ventas/carritos/{id}/items/",
                        "entonces": "el sistema responde HTTP 400 con código «entrada_invalida»",
                        "metodo": "POST", "path": "/api/ventas/carritos/{{carrito_id}}/items/", "rol": "cliente",
                        "body": {"variante_id": "{{variante_id}}", "cantidad": 0},
                        "tests": [
                            status(400),
                            t("Y el código de error es entrada_invalida", f"    {JSON}\n    pm.expect(json.codigo).to.eql('entrada_invalida');\n    pm.expect(json.detalle).to.have.property('cantidad');"),
                        ],
                    },
                    {
                        "nombre": "Quitar una prenda del carrito",
                        "dado": "que el carrito contiene la variante",
                        "cuando": "envío DELETE /api/ventas/carritos/{id}/items/ con {variante_id}",
                        "entonces": "el sistema responde HTTP 200 y el carrito queda sin ítems",
                        "metodo": "DELETE", "path": "/api/ventas/carritos/{{carrito_id}}/items/", "rol": "cliente",
                        "body": {"variante_id": "{{variante_id}}"},
                        "tests": [
                            status(200),
                            t("Y el carrito queda vacío", f"    {JSON}\n    pm.expect(json.items).to.be.empty;"),
                        ],
                    },
                    {
                        "nombre": "Consultar mi carrito",
                        "dado": "que tengo un carrito creado",
                        "cuando": "envío GET /api/ventas/carritos/{id}/",
                        "entonces": "el sistema responde HTTP 200 y el carrito me pertenece",
                        "metodo": "GET", "path": "/api/ventas/carritos/{{carrito_id}}/", "rol": "cliente",
                        "tests": [
                            status(200),
                            t("Y el carrito pertenece al cliente autenticado", f"    {JSON}\n    pm.expect(json.cliente_id).to.eql(pm.collectionVariables.get('cliente_id'));"),
                        ],
                    },
                ],
            },
            {
                "nombre": "Feature: Pedidos",
                "controlador": "PedidoViewSet (/api/ventas/pedidos/)",
                "escenarios": [
                    {
                        "nombre": "Generar pedido desde el carrito",
                        "dado": "que mi carrito abierto contiene 1 unidad de una variante con stock",
                        "cuando": "envío POST /api/ventas/pedidos/ con {carrito_id}",
                        "entonces": "el sistema responde HTTP 201, el pedido queda «creado» con total = precio × cantidad y el carrito pasa a «convertido»",
                        "metodo": "POST", "path": "/api/ventas/pedidos/", "rol": "cliente",
                        "pre": """\
// GIVEN: el carrito contiene 1 unidad de la variante
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/ventas/carritos/' + pm.collectionVariables.get('carrito_id') + '/items/', method: 'POST',
    header: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_cliente') },
    body: { mode: 'raw', raw: JSON.stringify({ variante_id: pm.collectionVariables.get('variante_id'), cantidad: 1 }) } }, () => {});""",
                        "body": {"carrito_id": "{{carrito_id}}"},
                        "tests": [
                            status(201),
                            t("Y el pedido queda en estado creado", f"    {JSON}\n    pm.expect(json.estado).to.eql('creado');\n    pm.expect(json.detalles).to.have.lengthOf(1);\n    pm.collectionVariables.set('pedido_id', json.id);"),
                            t("Y el total es precio × cantidad", f"    {JSON}\n    pm.expect(json.total_monto).to.eql(pm.collectionVariables.get('variante_precio'));"),
                            """\
// AND el carrito de origen queda convertido
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/ventas/carritos/' + pm.collectionVariables.get('carrito_id') + '/', method: 'GET',
    header: { 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_cliente') } }, (err, res) => {
    pm.test('Y el carrito pasa a estado convertido', () => pm.expect(res.json().estado).to.eql('convertido'));
});""",
                        ],
                    },
                    {
                        "nombre": "Rechazar pedido desde un carrito ya convertido",
                        "dado": "que el carrito ya generó un pedido",
                        "cuando": "envío POST /api/ventas/pedidos/ con el mismo carrito_id",
                        "entonces": "el sistema responde HTTP 400",
                        "metodo": "POST", "path": "/api/ventas/pedidos/", "rol": "cliente",
                        "body": {"carrito_id": "{{carrito_id}}"},
                        "tests": [status(400)],
                    },
                    {
                        "nombre": "Rechazar pedido de un carrito inexistente",
                        "dado": "que el carrito_id no existe",
                        "cuando": "envío POST /api/ventas/pedidos/",
                        "entonces": "el sistema responde HTTP 404",
                        "metodo": "POST", "path": "/api/ventas/pedidos/", "rol": "cliente",
                        "body": {"carrito_id": str(uuid.UUID(int=0))},
                        "tests": [status(404)],
                    },
                    {
                        "nombre": "Listar mis pedidos",
                        "dado": "que soy un cliente con pedidos",
                        "cuando": "envío GET /api/ventas/pedidos/",
                        "entonces": "el sistema responde HTTP 200 y solo veo mis propios pedidos",
                        "metodo": "GET", "path": "/api/ventas/pedidos/", "rol": "cliente",
                        "tests": [
                            status(200),
                            t("Y todos los pedidos pertenecen al cliente", f"    {JSON}\n    pm.expect(json).to.not.be.empty;\n    json.forEach(p => pm.expect(p.cliente_id).to.eql(pm.collectionVariables.get('cliente_id')));"),
                        ],
                    },
                    {
                        "nombre": "Impedir que el administrador cancele pedidos de clientes",
                        "dado": "que soy administrador",
                        "cuando": "envío POST /api/ventas/pedidos/{id}/cancelar/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "POST", "path": "/api/ventas/pedidos/{{pedido_id}}/cancelar/", "rol": "admin",
                        "tests": [status(403)],
                    },
                    {
                        "nombre": "Cancelar pedido pendiente de pago",
                        "dado": "que tengo un pedido en estado «creado»",
                        "cuando": "envío POST /api/ventas/pedidos/{id}/cancelar/",
                        "entonces": "el sistema responde HTTP 200 y el pedido queda «cancelado» (se libera la reserva)",
                        "metodo": "POST", "path": "/api/ventas/pedidos/{{pedido_id}}/cancelar/", "rol": "cliente",
                        "tests": [
                            status(200),
                            t("Y el pedido queda cancelado", f"    {JSON}\n    pm.expect(json.estado).to.eql('cancelado');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar cancelar un pedido ya cancelado",
                        "dado": "que el pedido ya fue cancelado",
                        "cuando": "envío POST /api/ventas/pedidos/{id}/cancelar/",
                        "entonces": "el sistema responde HTTP 400 con código «pedido_ya_cancelado»",
                        "metodo": "POST", "path": "/api/ventas/pedidos/{{pedido_id}}/cancelar/", "rol": "cliente",
                        "tests": [
                            status(400),
                            t("Y el código indica que ya estaba cancelado", f"    {JSON}\n    pm.expect(json.codigo).to.eql('pedido_ya_cancelado');"),
                        ],
                    },
                ],
            },
        ],
    },
    # =====================================================================
    {
        "coleccion": "SoftwareTextil - Pagos",
        "archivo": "05_pagos",
        "responsable": "Peñalva Humire, Javier Alonzo",
        "descripcion": "Módulo de ventas: registro y aprobación de pagos (apps/ventas/pagos).",
        "features": [
            {
                "nombre": "Feature: Registro de pagos",
                "controlador": "PagoViewSet (/api/ventas/pagos/)",
                "escenarios": [
                    {
                        "nombre": "Rechazar pago con monto distinto al total del pedido",
                        "dado": "que tengo un pedido «creado» y envío un monto diferente a su total",
                        "cuando": "envío POST /api/ventas/pagos/ con {pedido_id, monto: 1.00, metodo: yape, referencia}",
                        "entonces": "el sistema responde HTTP 400 con código «monto_no_coincide_con_pedido»",
                        "metodo": "POST", "path": "/api/ventas/pagos/", "rol": "cliente",
                        "pre": GIVEN_PEDIDO_CREADO,
                        "body": {"pedido_id": "{{pedido_id}}", "monto": "1.00", "metodo": "yape", "referencia": "YP-0001"},
                        "tests": [
                            status(400),
                            t("Y el código indica que el monto no coincide", f"    {JSON}\n    pm.expect(json.codigo).to.eql('monto_no_coincide_con_pedido');"),
                        ],
                    },
                    {
                        "nombre": "Exigir referencia para pagos con tarjeta",
                        "dado": "que pago con tarjeta el total exacto pero sin referencia",
                        "cuando": "envío POST /api/ventas/pagos/",
                        "entonces": "el sistema responde HTTP 400 con código «referencia_pago_invalida»",
                        "metodo": "POST", "path": "/api/ventas/pagos/", "rol": "cliente",
                        "body": {"pedido_id": "{{pedido_id}}", "monto": "{{pedido_total}}", "metodo": "tarjeta", "referencia": ""},
                        "tests": [
                            status(400),
                            t("Y el código indica referencia inválida", f"    {JSON}\n    pm.expect(json.codigo).to.eql('referencia_pago_invalida');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar método de pago no soportado",
                        "dado": "que intento pagar con un método que el sistema no acepta (bitcoin)",
                        "cuando": "envío POST /api/ventas/pagos/ con metodo: bitcoin",
                        "entonces": "el sistema responde HTTP 400 con código «entrada_invalida» en el campo «metodo»",
                        "metodo": "POST", "path": "/api/ventas/pagos/", "rol": "cliente",
                        "body": {"pedido_id": "{{pedido_id}}", "monto": "{{pedido_total}}", "metodo": "bitcoin", "referencia": "BTC-1"},
                        "tests": [
                            status(400),
                            t("Y el error se reporta en el método de pago", f"    {JSON}\n    pm.expect(json.codigo).to.eql('entrada_invalida');\n    pm.expect(json.detalle).to.have.property('metodo');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar campos no permitidos en el pago",
                        "dado": "que envío un campo extra «estado: aprobado» para autoaprobar el pago",
                        "cuando": "envío POST /api/ventas/pagos/",
                        "entonces": "el sistema responde HTTP 400 con código «entrada_invalida» y no registra el pago",
                        "metodo": "POST", "path": "/api/ventas/pagos/", "rol": "cliente",
                        "body": {"pedido_id": "{{pedido_id}}", "monto": "{{pedido_total}}", "metodo": "yape", "referencia": "YP-1", "estado": "aprobado"},
                        "tests": [
                            status(400),
                            t("Y se rechaza el campo no permitido", f"    {JSON}\n    pm.expect(json.codigo).to.eql('entrada_invalida');\n    pm.expect(JSON.stringify(json.detalle)).to.include('estado');"),
                        ],
                    },
                    {
                        "nombre": "Registrar pago por Yape",
                        "dado": "que tengo un pedido «creado» y pago el total exacto con referencia",
                        "cuando": "envío POST /api/ventas/pagos/ con {pedido_id, monto, metodo: yape, referencia}",
                        "entonces": "el sistema responde HTTP 201 y el pago queda «pendiente» de aprobación",
                        "metodo": "POST", "path": "/api/ventas/pagos/", "rol": "cliente",
                        "body": {"pedido_id": "{{pedido_id}}", "monto": "{{pedido_total}}", "metodo": "yape", "referencia": "YP-{{$timestamp}}"},
                        "tests": [
                            status(201),
                            t("Y el pago queda pendiente por el total del pedido", f"    {JSON}\n    pm.expect(json.estado).to.eql('pendiente');\n    pm.expect(json.monto_monto).to.eql(pm.collectionVariables.get('pedido_total'));\n    pm.collectionVariables.set('pago_id', json.id);"),
                        ],
                    },
                    {
                        "nombre": "Rechazar un segundo pago del mismo pedido",
                        "dado": "que el pedido ya tiene un pago registrado",
                        "cuando": "envío POST /api/ventas/pagos/ nuevamente",
                        "entonces": "el sistema responde HTTP 409 con código «pago_pedido_duplicado»",
                        "metodo": "POST", "path": "/api/ventas/pagos/", "rol": "cliente",
                        "body": {"pedido_id": "{{pedido_id}}", "monto": "{{pedido_total}}", "metodo": "efectivo"},
                        "tests": [
                            status(409),
                            t("Y el código indica pago duplicado", f"    {JSON}\n    pm.expect(json.codigo).to.eql('pago_pedido_duplicado');"),
                        ],
                    },
                    {
                        "nombre": "Listar mis pagos con paginación",
                        "dado": "que soy un cliente con pagos registrados",
                        "cuando": "envío GET /api/ventas/pagos/?pagina=1&tamano=5",
                        "entonces": "el sistema responde HTTP 200 con como máximo 5 resultados y el total",
                        "metodo": "GET", "path": "/api/ventas/pagos/", "query": {"pagina": "1", "tamano": "5"}, "rol": "cliente",
                        "tests": [
                            status(200),
                            t("Y la respuesta está paginada", f"    {JSON}\n    pm.expect(json.total).to.be.at.least(1);\n    pm.expect(json.resultados).to.have.length.at.most(5);"),
                        ],
                    },
                    {
                        "nombre": "Consultar mi pago",
                        "dado": "que registré un pago",
                        "cuando": "envío GET /api/ventas/pagos/{id}/",
                        "entonces": "el sistema responde HTTP 200 con el pago, su método y su estado",
                        "metodo": "GET", "path": "/api/ventas/pagos/{{pago_id}}/", "rol": "cliente",
                        "tests": [
                            status(200),
                            t("Y retorna el pago solicitado", f"    {JSON}\n    pm.expect(json.id).to.eql(pm.collectionVariables.get('pago_id'));\n    pm.expect(json.metodo).to.eql('yape');\n    pm.expect(json.estado).to.eql('pendiente');"),
                        ],
                    },
                ],
            },
            {
                "nombre": "Feature: Aprobación de pagos",
                "controlador": "PagoViewSet.aprobar / rechazar (/api/ventas/pagos/{id}/)",
                "escenarios": [
                    {
                        "nombre": "Impedir que un cliente apruebe pagos",
                        "dado": "que soy el cliente dueño del pago",
                        "cuando": "envío POST /api/ventas/pagos/{id}/aprobar/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "POST", "path": "/api/ventas/pagos/{{pago_id}}/aprobar/", "rol": "cliente",
                        "tests": [status(403)],
                    },
                    {
                        "nombre": "Aprobar pago como administrador",
                        "dado": "que soy administrador y existe un pago «pendiente»",
                        "cuando": "envío POST /api/ventas/pagos/{id}/aprobar/",
                        "entonces": "el sistema responde HTTP 200, el pago queda «aprobado» y el pedido pasa a «pagado»",
                        "metodo": "POST", "path": "/api/ventas/pagos/{{pago_id}}/aprobar/", "rol": "admin",
                        "tests": [
                            status(200),
                            t("Y el pago queda aprobado", f"    {JSON}\n    pm.expect(json.estado).to.eql('aprobado');"),
                            """\
// AND el pedido asociado queda pagado
pm.sendRequest({ url: pm.variables.get('base_url') + '/api/ventas/pedidos/' + pm.collectionVariables.get('pedido_id') + '/', method: 'GET',
    header: { 'Authorization': 'Bearer ' + pm.collectionVariables.get('token_admin') } }, (err, res) => {
    pm.test('Y el pedido pasa a estado pagado', () => pm.expect(res.json().estado).to.eql('pagado'));
});""",
                        ],
                    },
                    {
                        "nombre": "Rechazar reprocesar un pago ya aprobado",
                        "dado": "que el pago ya fue aprobado",
                        "cuando": "envío POST /api/ventas/pagos/{id}/rechazar/",
                        "entonces": "el sistema responde HTTP 409 con código «pago_ya_procesado»",
                        "metodo": "POST", "path": "/api/ventas/pagos/{{pago_id}}/rechazar/", "rol": "admin",
                        "tests": [
                            status(409),
                            t("Y el código indica que ya fue procesado", f"    {JSON}\n    pm.expect(json.codigo).to.eql('pago_ya_procesado');"),
                        ],
                    },
                ],
            },
        ],
    },
    # =====================================================================
    {
        "coleccion": "SoftwareTextil - Despachos",
        "archivo": "06_despachos",
        "responsable": "Gamma, Fernando",
        "descripcion": "Módulo de ventas: despachos y guías de remisión (apps/ventas/despachos).",
        "features": [
            {
                "nombre": "Feature: Despachos",
                "controlador": "DespachoViewSet (/api/ventas/despachos/)",
                "escenarios": [
                    {
                        "nombre": "Rechazar despacho de un pedido no pagado",
                        "dado": "que el cliente tiene un pedido en estado «creado» (sin pago aprobado)",
                        "cuando": "envío POST /api/ventas/despachos/ con {pedido_id, direccion_entrega}",
                        "entonces": "el sistema responde HTTP 400 con código «pedido_no_pagado»",
                        "metodo": "POST", "path": "/api/ventas/despachos/", "rol": "inventario",
                        "pre": GIVEN_PEDIDO_CREADO,
                        "body": {"pedido_id": "{{pedido_id}}", "direccion_entrega": "Av. Ejército 123, Arequipa"},
                        "tests": [
                            status(400),
                            t("Y el código indica que el pedido no está pagado", f"    {JSON}\n    pm.expect(json.codigo).to.eql('pedido_no_pagado');"),
                        ],
                    },
                    {
                        "nombre": "Impedir que un cliente programe despachos",
                        "dado": "que soy un cliente autenticado",
                        "cuando": "envío POST /api/ventas/despachos/",
                        "entonces": "el sistema responde HTTP 403",
                        "metodo": "POST", "path": "/api/ventas/despachos/", "rol": "cliente",
                        "body": {"pedido_id": "{{pedido_id}}", "direccion_entrega": "Av. Ejército 123, Arequipa"},
                        "tests": [status(403)],
                    },
                    {
                        "nombre": "Programar despacho de un pedido pagado",
                        "dado": "que soy el encargado de inventario y el pago del pedido fue aprobado (pedido «pagado»)",
                        "cuando": "envío POST /api/ventas/despachos/ con {pedido_id, direccion_entrega}",
                        "entonces": "el sistema responde HTTP 201 y el despacho queda «pendiente»",
                        "metodo": "POST", "path": "/api/ventas/despachos/", "rol": "inventario",
                        "pre": GIVEN_PEDIDO_PAGADO,
                        "body": {"pedido_id": "{{pedido_id}}", "direccion_entrega": "Av. Ejército 123, Arequipa"},
                        "tests": [
                            status(201),
                            t("Y el despacho queda pendiente para el pedido", f"    {JSON}\n    pm.expect(json.estado).to.eql('pendiente');\n    pm.expect(json.pedido_id).to.eql(pm.collectionVariables.get('pedido_id'));\n    pm.collectionVariables.set('despacho_id', json.id);"),
                        ],
                    },
                    {
                        "nombre": "Rechazar un segundo despacho para el mismo pedido",
                        "dado": "que el pedido ya tiene un despacho programado",
                        "cuando": "envío POST /api/ventas/despachos/ con el mismo pedido_id",
                        "entonces": "el sistema responde HTTP 409",
                        "metodo": "POST", "path": "/api/ventas/despachos/", "rol": "inventario",
                        "body": {"pedido_id": "{{pedido_id}}", "direccion_entrega": "Otra dirección"},
                        "tests": [status(409)],
                    },
                    {
                        "nombre": "Consultar un despacho",
                        "dado": "que existe un despacho programado",
                        "cuando": "envío GET /api/ventas/despachos/{id}/",
                        "entonces": "el sistema responde HTTP 200 con el despacho, su pedido y su dirección de entrega",
                        "metodo": "GET", "path": "/api/ventas/despachos/{{despacho_id}}/", "rol": "inventario",
                        "tests": [
                            status(200),
                            t("Y retorna el despacho solicitado", f"    {JSON}\n    pm.expect(json.id).to.eql(pm.collectionVariables.get('despacho_id'));\n    pm.expect(json.direccion_entrega).to.eql('Av. Ejército 123, Arequipa');"),
                        ],
                    },
                    {
                        "nombre": "Rechazar confirmar un despacho sin preparar",
                        "dado": "que el despacho sigue «pendiente» (no fue preparado)",
                        "cuando": "envío POST /api/ventas/despachos/{id}/confirmar/ con la guía de remisión",
                        "entonces": "el sistema responde HTTP 400 con código «despacho_no_preparado»",
                        "metodo": "POST", "path": "/api/ventas/despachos/{{despacho_id}}/confirmar/", "rol": "inventario",
                        "body": {"serie": "T001", "numero": "{{$timestamp}}", "transportista": "Transportes Arequipa SAC"},
                        "tests": [
                            status(400),
                            t("Y el código indica que el despacho no está preparado", f"    {JSON}\n    pm.expect(json.codigo).to.eql('despacho_no_preparado');"),
                        ],
                    },
                    {
                        "nombre": "Preparar despacho",
                        "dado": "que existe un despacho «pendiente»",
                        "cuando": "envío POST /api/ventas/despachos/{id}/preparar/",
                        "entonces": "el sistema responde HTTP 200, el despacho queda «preparado» y registra al responsable",
                        "metodo": "POST", "path": "/api/ventas/despachos/{{despacho_id}}/preparar/", "rol": "inventario", "body": {},
                        "tests": [
                            status(200),
                            t("Y el despacho queda preparado con responsable", f"    {JSON}\n    pm.expect(json.estado).to.eql('preparado');\n    pm.expect(json.responsable_id).to.not.be.null;"),
                        ],
                    },
                    {
                        "nombre": "Confirmar despacho con guía de remisión",
                        "dado": "que el despacho está «preparado» y tengo una guía de remisión única",
                        "cuando": "envío POST /api/ventas/despachos/{id}/confirmar/ con {serie, numero, transportista}",
                        "entonces": "el sistema responde HTTP 200 y el despacho queda «confirmado»",
                        "metodo": "POST", "path": "/api/ventas/despachos/{{despacho_id}}/confirmar/", "rol": "inventario",
                        "body": {"serie": "T001", "numero": "{{$timestamp}}", "transportista": "Transportes Arequipa SAC"},
                        "tests": [
                            status(200),
                            t("Y el despacho queda confirmado", f"    {JSON}\n    pm.expect(json.estado).to.eql('confirmado');\n    pm.expect(json.fecha_confirmacion).to.not.be.null;"),
                        ],
                    },
                    {
                        "nombre": "Rechazar cancelar un despacho confirmado",
                        "dado": "que el despacho ya fue confirmado",
                        "cuando": "envío POST /api/ventas/despachos/{id}/cancelar/",
                        "entonces": "el sistema responde HTTP 409 con código «despacho_confirmado»",
                        "metodo": "POST", "path": "/api/ventas/despachos/{{despacho_id}}/cancelar/", "rol": "inventario",
                        "tests": [
                            status(409),
                            t("Y el código indica que ya estaba confirmado", f"    {JSON}\n    pm.expect(json.codigo).to.eql('despacho_confirmado');"),
                        ],
                    },
                    {
                        "nombre": "Listar despachos como administrador",
                        "dado": "que soy administrador y existen despachos registrados",
                        "cuando": "envío GET /api/ventas/despachos/",
                        "entonces": "el sistema responde HTTP 200 e incluye el despacho confirmado",
                        "metodo": "GET", "path": "/api/ventas/despachos/", "rol": "admin",
                        "tests": [
                            status(200),
                            t("Y la lista incluye el despacho confirmado", f"    {JSON}\n    const d = json.find(x => x.id === pm.collectionVariables.get('despacho_id'));\n    pm.expect(d, 'despacho en la lista').to.exist;\n    pm.expect(d.estado).to.eql('confirmado');"),
                        ],
                    },
                ],
            },
        ],
    },
]