# Pruebas de API BDD con Postman (Práctica 08)

Cada **colección** es un módulo del monolito modular, cada **carpeta** una *Feature* (un
controlador REST) y cada **request** un *Escenario*:

- **GIVEN** en *Pre-request*: datos y sesión previos.
- **WHEN** en la petición (*Send*).
- **THEN** en *Scripts › Post-response*, con `pm.test()` y `pm.expect()` (Chai BDD).

| Colección | Responsable | Features | Escenarios |
|---|---|---|---|
| `01_usuarios` | Gutierrez Castilla, Carlos Enrique | Autenticación, Gestión de usuarios, Roles | 14 |
| `02_catalogo` | Huayhua Perez, Lizzy Arlette | Categorías, Tipos de producto, Prendas, Variantes | 14 |
| `03_inventario` | Condori Pallardel, Alejandro | Consulta de stock, Movimientos, Reportes | 14 |
| `04_pedidos` | Quispe Suarez, Angelo Josué | Carrito de compras, Pedidos | 14 |
| `05_pagos` | Peñalva Humire, Javier Alonzo | Registro de pagos, Aprobación de pagos | 11 |
| `06_despachos` | Gamma, Fernando | Despachos | 10 |

La especificación Dado/Cuando/Entonces de los 77 escenarios está en
[`docs/api/especificaciones-bdd.md`](../../../docs/api/especificaciones-bdd.md).

## Ejecutar

Con el backend levantado y los datos demo (`uv run python manage.py sembrar_demo`):

```bash
npx --yes newman run tests/api/postman/04_pedidos.postman_collection.json \
  -e tests/api/postman/local.postman_environment.json
```

- `local.postman_environment.json` apunta a `http://127.0.0.1:8000` (runserver).
- `jenkins.postman_environment.json` apunta a `http://127.0.0.1:8083` (contenedor `web`).

Un script a nivel de colección inicia sesión con `admin`, `cliente` e `inventario`
(contraseña `demo_password`) y guarda sus JWT en variables de colección. Cada colección
corre sola y en orden, porque los escenarios comparten `carrito_id`, `pedido_id`,
`pago_id`, etc.

## Regenerar

Las colecciones se generan desde `generador/escenarios.py`, la única fuente de los
escenarios. Al modificarla, regenera las colecciones y la especificación:

```bash
cd tests/api/postman/generador && python3 construir.py /tmp/postman-bdd
cp /tmp/postman-bdd/postman/0*.json .. && cp /tmp/postman-bdd/especificaciones_bdd.md ../../../../docs/api/especificaciones-bdd.md
```
