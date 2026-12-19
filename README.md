# SoftwareTextil

SoftwareTextil es un sistema web para una tienda de ropa. Permite publicar prendas, controlar cuántas unidades hay en el almacén y seguir una compra desde el carrito hasta el despacho. Es un proyecto académico de **Ingeniería de Software II (2026-B)**.

## Inicio rápido

Para probar la aplicación en Linux, instala **Git, Make, curl, PostgreSQL 16 o posterior, uv y Node.js con npm**. El proyecto usa Python 3.11 y recomienda Node.js 22.14.0. Si ya tienes el repositorio, abre la terminal en su carpeta y ejecuta solo `make demo`.

```bash
git clone https://github.com/javierRock/SoftwareTextil.git
cd SoftwareTextil
make demo
```

Abre la [tienda en tu navegador](http://127.0.0.1:8083/). Entra con el usuario `admin` y la contraseña `Zuren2026!`. La demostración trae prendas e inventario de ejemplo. Para detenerla, usa `make stop`. Si el puerto está ocupado, prueba `make demo DEMO_PORT=0` y abre la dirección que aparece en la terminal.

## Índice

1. [Equipo y propósito](#equipo)
2. [Qué puede hacer cada usuario](#funcionalidades)
   - [Pantallas del proyecto](#pantallas-del-proyecto)
3. [Modelo de dominio y arquitectura](#modelo-dominio)
4. [Prácticas y organización del trabajo](#practicas)
5. [Tecnologías e instalación](#tecnologias)
6. [API REST y Swagger](#servicios-rest)
7. [Pruebas](#calidad)
8. [Integración y despliegue con Jenkins](#cicd)
   - [Etapas del pipeline](#etapas-del-pipeline)
   - [Captura y resultados del build #19](#evidencia-del-build-19)
9. [Documentación de apoyo](#referencias)

<a id="equipo"></a>
## 1. Equipo y propósito

| Integrante | Módulo a cargo | Commits · tareas del parcial |
| --- | --- | --- |
| Carlos Enrique Gutierrez Castilla | Usuarios, autenticación y roles | 8 · 3 |
| Lizzy Arlette Huayhua Perez | Catálogo | 20 · 6 |
| Alejandro Condori Pallardel | Inventario | 27 · 5 |
| Angelo Josué Quispe Suarez | Carrito y pedidos | 46 · 7 |
| Javier Alonzo Peñalva Humire | Pagos | 8 · 3 |
| Fernando Antonio Gama Llicahua | Despachos | 59 · 6 |

Los conteos corresponden a la [revisión del parcial](https://github.com/javierRock/SoftwareTextil/commit/342bb74cdd439980590f9c0a5a48e72cbe769b86) y a las tareas #75 a #104. Las [guías por integrante](docs/guias/README.md) muestran los cambios por módulo.

<a id="proposito"></a>
### Propósito

Una tienda necesita saber qué puede vender y qué pedidos le falta entregar. SoftwareTextil reúne esa información: el catálogo dice qué se ofrece, el inventario dice cuánto queda y cada pedido permite revisar si ya se registró el pago o se hizo el despacho.

<a id="funcionalidades"></a>
## 2. Qué puede hacer cada usuario

| Usuario | Qué puede hacer |
| --- | --- |
| Visitante | Ver el catálogo y registrarse. |
| Cliente | Agregar prendas al carrito, hacer un pedido, registrar el pago y consultar sus compras. |
| Administrador | Gestionar el catálogo y los usuarios, y aprobar o rechazar pagos. |
| Encargado de inventario | Registrar entradas y salidas, revisar alertas de pocas existencias y confirmar despachos. |

**Ejemplo:** un cliente elige dos camisas negras de talla M. Al crear el pedido, el sistema reserva esas dos camisas para que nadie más las compre. Si el pedido se cancela, la reserva se libera. Si la tienda aprueba el pago y confirma el despacho, el almacén registra la salida y genera la guía de remisión.

### Pantallas del proyecto

Estas imágenes son **prototipos de SoftwareTextil**: muestran cómo se diseñó cada tarea. Algunos campos y botones se ven distintos en la aplicación actual.

#### Acceso y compras

**Inicio de sesión.** Es la entrada a la aplicación. En la demo se ingresa con el nombre de usuario y la contraseña.

![Prototipo de la pantalla de inicio de sesión](assets/figuras_prototipo/01-login.png)

**Catálogo.** El cliente busca prendas y consulta sus características antes de elegir qué comprar.

![Prototipo del catálogo de SoftwareTextil](assets/figuras_prototipo/02-catalogo-productos.png)

**Carrito.** El cliente revisa las prendas seleccionadas, sus cantidades y el total antes de crear el pedido.

![Prototipo del carrito con los productos elegidos y el total](assets/figuras_prototipo/03-carrito-compras.png)

#### Administración e inventario

**Panel de control.** Reúne información de los usuarios, el catálogo y las alertas del almacén.

![Prototipo del panel de control administrativo](assets/figuras_prototipo/08-panel-control-admin.png)

**Inventario.** El encargado consulta las cantidades disponibles y ve qué prendas necesitan reposición.

![Prototipo de la lista de inventario y sus alertas de pocas existencias](assets/figuras_prototipo/07-gestion-pedidos-admin.png)

**Registro de entrada.** Cuando llegan productos al almacén, el encargado indica la prenda y la cantidad que debe sumarse.

![Prototipo del formulario para registrar una entrada de inventario](assets/figuras_prototipo/05-registrar-ingreso.png)

**Registro de salida.** Cuando se retiran prendas del almacén, el encargado registra la cantidad y el motivo.

![Prototipo del formulario para registrar una salida de inventario](assets/figuras_prototipo/04-registrar-salida.png)

#### Despacho

**Guía de remisión.** Identifica al destinatario y las prendas que se trasladan en la entrega.

![Prototipo de la vista previa de la guía de remisión](assets/figuras_prototipo/06-guia-remision.png)

En [Prototipos](docs/prototipo.md) se puede consultar el diseño completo. La facturación electrónica y la contabilidad aparecen en ese diseño inicial y no forman parte de la demostración actual.

<a id="modelo-dominio"></a>
## 3. Modelo de dominio y arquitectura

El **modelo de dominio** describe las cosas que la tienda maneja y sus reglas. Por ejemplo, una prenda tiene variantes: una camisa negra de talla M y una de talla L son variantes distintas. Cada una tiene su propia cantidad en el almacén.

```mermaid
classDiagram
    Prenda "1" --> "*" VariantePrenda : tiene
    VariantePrenda "1" --> "0..1" StockVariante : tiene existencias
    CarritoCompras "1" --> "0..1" Pedido : da origen a
    Pedido "1" *-- "1..*" DetallePedido : contiene
    DetallePedido "*" --> "1" VariantePrenda : identifica
    Pedido "1" --> "0..1" Pago : registra
    Pedido "1" --> "0..1" Despacho : prepara
    Despacho "1" --> "0..1" GuiaRemision : genera
```

<a id="arquitectura"></a>
SoftwareTextil se instala como **una sola aplicación**, pero el código se divide en módulos: usuarios, catálogo, inventario y ventas. Dentro de ventas están carrito, pedidos, pagos y despachos. Esta forma de organizar el código según las tareas de la tienda se conoce como **diseño guiado por el dominio (DDD)**.

Cuando el encargado registra una entrada al almacén, la pantalla hecha con React envía los datos a Django. Django valida la petición, aplica las reglas de inventario y guarda el movimiento en PostgreSQL. En el código, esas responsabilidades se separan así:

| Carpeta de cada módulo | Qué hace |
| --- | --- |
| `presentation` | Recibe los datos de la pantalla y responde. |
| `application` | Coordina una tarea, como registrar una entrada. |
| `domain` | Define y comprueba las reglas de la tienda. |
| `infrastructure` | Lee y guarda los datos en PostgreSQL. |

Los módulos están en [`apps/`](apps/), las pantallas en [`frontend/inventario/`](frontend/inventario/) y la configuración de Django en [`config/`](config/). El [mapa de paquetes](docs/arquitectura.md#15-estructura-de-paquetes) y el [modelo de datos](docs/modelo_datos.md) tienen más detalle.

<a id="practicas"></a>
## 4. Prácticas y organización del trabajo

- **Separar responsabilidades:** la regla que impide vender más unidades de las disponibles puede probarse sin abrir el navegador ni usar la base de datos. Esa separación aplica ideas de SOLID.
- **Mantener el código legible:** el equipo usa nombres del negocio, como `Pedido` y `VariantePrenda`. Ruff revisa el estilo de Python y ESLint revisa JavaScript.
- **Probar antes de cambiar:** un caso de [desarrollo guiado por pruebas (TDD)](docs/testing-automation/tdd-refactorizacion.md) muestra cómo reproducir un problema con una prueba y comprobar su corrección.

<a id="gestion"></a>
El equipo organiza requisitos, mejoras y correcciones en [GitHub Project](https://github.com/users/javierRock/projects/2/views/1). Cada tarea se registra como un *issue*: una ficha con responsable y lista de comprobaciones. En el tablero pasa de pendiente a trabajo de la semana, en curso, en validación y terminada. Por ejemplo, la [tarea #236](https://github.com/javierRock/SoftwareTextil/issues/236) vincula la corrección del aviso de ingreso con su validación en Selenium.

<a id="repositorio"></a>
Los cambios pasan de `feature/*` a `dev` mediante una solicitud de integración (*pull request*). `dev` reúne el trabajo del equipo y `main` recibe las entregas estables. El [PR #241](https://github.com/javierRock/SoftwareTextil/pull/241) muestra la integración del ajuste de Jenkins y su evidencia.

<a id="tecnologias"></a>
## 5. Tecnologías e instalación

| Tecnología | Para qué se usa |
| --- | --- |
| React y Vite | Mostrar y construir las pantallas que usa el usuario. |
| Python, Django y Django REST Framework | Ejecutar las reglas de la tienda y recibir peticiones de la interfaz. |
| PostgreSQL | Guardar prendas, existencias, pedidos y movimientos. |
| Make, uv y npm | Preparar la aplicación e instalar sus dependencias. |
| Jenkins | Ejecutar las pruebas y desplegar la versión aprobada. |

<a id="instalacion"></a>
La [demo local](#inicio-rápido) inicia su propia base de datos y guarda sus datos en `.local/`. **No requiere Docker** ni un servidor PostgreSQL ya configurado: sí necesita que estén instalados los programas de PostgreSQL (`pg_config`, `initdb` y `pg_ctl`). En Windows, puedes seguir los pasos desde un entorno Linux como WSL.

| Comando | Qué hace |
| --- | --- |
| `make prerequisites` | Comprueba las herramientas de construcción. |
| `make demo` | Inicia la aplicación y vuelve a cargar los datos de ejemplo. |
| `make run` | Inicia la aplicación sin restablecer los datos de ejemplo. |
| `make status` / `make stop` | Consulta el estado o detiene la demo. |

### Usuarios de demostración

`admin`, `inventario` y `cliente` permiten probar sus respectivos roles. Los tres usan `Zuren2026!`, una contraseña de ejemplo para la demo local.

### Backend y base de datos

Si prefieres usar un PostgreSQL que ya tienes instalado, crea una base y un usuario llamados `software_textil`. Copia [`.env.example`](.env.example) a `.env`, ajusta la contraseña y los datos de conexión, y ejecuta:

```bash
make deps frontend-build
uv run --locked python manage.py migrate
uv run --locked python manage.py runserver
```

Esta forma de desarrollo abre la aplicación en `http://127.0.0.1:8000/`. El [tutorial de construcción](tutorial.md) explica los comandos con más detalle.

<a id="servicios-rest"></a>
## 6. API REST y Swagger

La **API** es el medio por el que la pantalla consulta o modifica datos del servidor. `GET` consulta información; `POST` envía datos, por ejemplo, para crear un pedido.

| Módulo | Ejemplo | Qué hace |
| --- | --- | --- |
| Usuarios | `POST /api/auth/login/` | Inicia sesión. |
| Catálogo | `GET /api/prendas/?texto=camisa` | Busca prendas por nombre. |
| Inventario | `GET /api/stock/bajo-minimo/` | Lista variantes con pocas unidades. |
| Carrito | `GET /api/ventas/carritos/` | Consulta los carritos del usuario. |
| Pedidos | `GET /api/ventas/pedidos/` | Consulta pedidos. |
| Pagos | `POST /api/ventas/pagos/` | Registra el pago de un pedido. |
| Despachos | `GET /api/ventas/despachos/` | Consulta despachos. |

Prueba las operaciones en [Swagger de la demo local](http://127.0.0.1:8083/api/docs/). Las operaciones protegidas requieren iniciar sesión y usar el token devuelto por la API. El [contrato OpenAPI](docs/api/openapi.yaml) describe las rutas, los parámetros, los datos y las respuestas. La [guía de pruebas de API](docs/api/especificaciones-bdd.md) contiene ejemplos.

<a id="calidad"></a>
## 7. Pruebas

Una **prueba unitaria** comprueba una regla pequeña, como rechazar una salida de almacén mayor que las existencias. Una **prueba de integración** comprueba que varias partes funcionen juntas, por ejemplo, que al crear un pedido se guarde la reserva en PostgreSQL. Una **prueba funcional** recorre la aplicación desde el navegador como lo haría un usuario.

```bash
make db-up test  # inicia la base de pruebas y ejecuta las validaciones
make db-down     # detiene esa base
```

`make db-up reportes` genera los resultados de Python y su cobertura: qué parte del código recorrieron las pruebas. Los archivos quedan en `build/reports/`. La base de pruebas es independiente de la demo.

<a id="cicd"></a>
## 8. Integración y despliegue con Jenkins

Jenkins lee las instrucciones del [`Jenkinsfile`](Jenkinsfile). Construye un ZIP, lo prueba en una instalación temporal y, si pasa las verificaciones, actualiza la [demo persistente](http://127.0.0.1:8084/). Al terminar elimina el entorno temporal; la demo sigue disponible con sus propios datos.

### Etapas del pipeline

| # | Etapa | Qué comprueba o entrega |
| --- | --- | --- |
| 1 | Construcción | Instala dependencias, compila React y prepara el ZIP de la aplicación. |
| 2 | Pruebas unitarias y cobertura | pytest y Node ejecutan las pruebas y dejan sus resultados y cobertura. |
| 3 | Análisis SonarQube | Analiza el código y recibe la cobertura de las pruebas. |
| 4 | Quality Gate | Comprueba si el análisis cumple las condiciones de calidad. Si no, se detiene. |
| 5 | Entorno temporal de pruebas | Inicia la versión empaquetada con una base de ejemplo. |
| 6 | Rendimiento con JMeter | Mide si la aplicación responde a tiempo bajo carga. |
| 7 | Pruebas funcionales con Selenium | Abre el navegador y comprueba el ingreso, el catálogo y el inventario. |
| 8 | Pruebas de API con Postman y Newman | Comprueba códigos HTTP, tiempos de respuesta y reglas del negocio. |
| 9 | Seguridad con OWASP ZAP | Revisa pasivamente las respuestas de la aplicación de pruebas. |
| 10 | Desplegar demo | Arranca la versión aprobada, verifica la aplicación y archiva el ZIP y su suma de verificación SHA-256. |

### Evidencia del build #19

El [build #19](http://localhost:8080/job/sotfwareTextil/19/) terminó con éxito en **1 min 46 s**. Jenkins detectó por sondeo el commit [`9ca9e5e`](https://github.com/javierRock/SoftwareTextil/commit/9ca9e5e1236bd17d3877c733d031e1b4d5a09c36) en `feature/parcial3-entrega` y ejecutó las diez etapas.

[![Build #19 de Jenkins: diez etapas aprobadas y cierre correcto del entorno temporal](docs/entrega-parcial3/capturas/jenkins-19-etapas.png)](docs/entrega-parcial3/capturas/jenkins-19-etapas.png)

| Verificación | Resultado |
| --- | --- |
| Pruebas | **614 resultados aprobados, 0 fallos:** 451 de pytest, 6 de Node, 4 de Selenium y 153 comprobaciones de Newman. |
| Calidad del código | Quality Gate aprobado y **86,60 %** de cobertura de Python. |
| Velocidad | **60 respuestas HTTP 200**. La más lenta tomó 229 ms, por debajo del límite de 2 s. |
| Seguridad | ZAP registró un hallazgo informativo y ninguna alerta baja, media o alta. |
| Entrega | La página principal y Swagger respondieron HTTP 200. Se archivó el ZIP y se comprobó su SHA-256. |

En el equipo de Jenkins se pueden abrir los [resultados de pruebas](http://localhost:8080/job/sotfwareTextil/19/testReport/), los [archivos del build](http://localhost:8080/job/sotfwareTextil/19/artifact/) y el [Swagger de la demo desplegada](http://127.0.0.1:8084/api/docs/).

Este build comprueba la ejecución automática **por sondeo**: Jenkins consultó el repositorio y detectó un cambio. El disparo por **webhook** (cuando GitHub avisa a Jenkins) aún queda pendiente de verificación. La entrega es automática, sin contenedores. La [guía de Jenkins](docs/refactoring/pipeline-jenkins.md) explica cómo configurarla.

<a id="referencias"></a>
## 9. Documentación de apoyo

- [Prototipos y pantallas](docs/prototipo.md) · [Modelo de dominio y diagramas UML](docs/modelo_dominio.md) · [Arquitectura](docs/arquitectura.md).
- [Construcción y uso de Make](tutorial.md) · [Pruebas y cobertura](docs/testing-automation/README.md) · [Flujo de ramas](docs/flujo_git.md).
- [Evidencias de la rúbrica, tareas y entrega](docs/entrega-parcial3/README.md) · [Notas de la versión v1.0.0](docs/entrega-parcial3/v1.0.0.md).
