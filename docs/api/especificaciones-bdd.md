# Escenarios BDD de la API

Las seis [colecciones Postman](../../tests/api/postman/) de `dev` se mantienen.
Se adaptaron estos escenarios del [PR #112](https://github.com/javierRock/SoftwareTextil/pull/112)
al [contrato actual](openapi.yaml), con datos demo y tiempos menores a 2 s:

| Colección | Dado | Cuando | Entonces |
| --- | --- | --- | --- |
| Catálogo | El catálogo demo se ha publicado | Un visitante llama `GET /api/variantes/` sin filtro `activa` | HTTP 200, la lista incluye `ZR-01-M` y todas las variantes están activas |
| Inventario | Un encargado consulta un almacén con existencias | Solicita `GET /api/stock/` | HTTP 200, hay existencias y en cada fila `disponible = actual − reservado` |
| Inventario | Un encargado intenta consultar el historial | Solicita `GET /api/movimientos/` sin `stock_id` | HTTP 400 y la respuesta indica que debe identificar el stock |
| Pedidos | Un cliente se autenticó | Envía `POST /api/ventas/pedidos/` con un UUID válido sin carrito asociado | HTTP 404 y código `carrito_no_encontrado` |

Las colecciones restantes cubren, entre otros, renovación JWT, permisos de
usuarios, paginación de pagos y el flujo desde el carrito hasta la confirmación
con guía de remisión. Para ejecutar las seis, levanta
[el despliegue local con datos demo](../../README.md#instalacion):

```bash
mkdir -p build/reports
for modulo in usuarios catalogo inventario pedidos pagos despachos; do
  npx --yes newman@6.2.2 run "tests/api/postman/$modulo.postman_collection.json" \
    -e tests/api/postman/local.postman_environment.json -r cli,junit \
    --env-var base_url=http://127.0.0.1:8083 \
    --reporter-junit-export "build/reports/newman-$modulo-junit.xml" || exit 1
done
```

Swagger UI lee el mismo esquema desde `/api/schema/`. `make django-check`
regenera el esquema en un archivo temporal, valida OpenAPI y exige que no
difiera de `openapi.yaml`. Los errores del contrato distinguen validaciones por
campo, respuestas de DRF y errores de negocio (`codigo` y `detalle` en ventas).
