# Plan de trabajo — Parcial 3 (Proyecto Final) + Práctica 8 · SoftwareTextil

## Contexto

- **Parcial 3:** 14/12/2026 · **Entregables:** 18/12/2026.
- Se evalúa con la rúbrica técnica de 11 criterios (**21 pts**). Hoy tenemos **≈10 pts**.
  Lo que falta es sobre todo pipeline: pruebas de API, rendimiento, seguridad y
  despliegue con Docker.
- La **Práctica 8** (rediseño a monolito modular) pide: tabla de *design/architectural
  smells* con estrategia de rediseño, pruebas BDD en Postman, OpenAPI/Swagger, JWT y
  evidencia en GitHub Project + commits.
- **Fernando Gamma** se unió al final y aún **no tiene commits**. La rúbrica exige que
  cada integrante implemente al menos un módulo y tenga commits, tareas y checklist.
  Se le asigna el **módulo Despachos** y la **entrega con Docker**.
- Hallazgo importante: las pruebas Selenium de la rama `lab06/selenium-create-product`
  prueban **otro proyecto** (`springbootwebapp`), no SoftwareTextil. Hay que hacer
  pruebas funcionales propias.

## Estado actual vs. rúbrica

| # | Criterio (pts) | Hoy | Falta | Responsable |
|---|---|---|---|---|
| 1 | Repositorio (2) | 1–2 | Llevar `dev` → `main` (178 commits de atraso); README con secciones OpenAPI y CI/CD | Angelo |
| 2 | Pipeline CI/CD (2) | 1 | Disparo automático por commit (`triggers`) | Angelo |
| 3 | Construcción automática (2) | 2 ✅ | — | — |
| 4 | Análisis estático (2) | 1 | Fusionar PR #46 (Sonar activo + Quality Gate) | Angelo |
| 5 | Pruebas unitarias (2) | 2 ✅ | Mantener la cobertura ≥ 85 % | Todos |
| 6 | Pruebas funcionales (2) | 0 | Selenium contra la SPA de SoftwareTextil + etapa en Jenkins | Alejandro |
| 7 | Pruebas de API (2) | 0 | Postman BDD por módulo + `newman` en Jenkins | Todos (Angelo integra) |
| 8 | Rendimiento (2) | 0 | JMeter `.jmx` + etapa en Jenkins | Angelo |
| 9 | Seguridad (2) | 0 | OWASP ZAP baseline + etapa en Jenkins | Javier |
| 10 | Gestión de issues (1) | 1 ✅ | Crear las issues nuevas de este plan en el Project | Todos |
| 11 | Entrega con Docker (2) | 0 | `Dockerfile` + etapa Docker en Jenkins | **Fernando** |

## Reparto por integrante

Cada integrante: **1 issue por tarea** en GitHub Project (columnas TO-DO → CURRENT
ITERATION → IN PROGRESS → FIX VALIDATION → DONE), su **rama `feature/<tarea>-<nombre>`**,
commits con `Fix #N`, PR a `dev` y un **checklist** en la issue.

### Fernando Gamma — Despachos + Entrega con Docker (criterio 11)
**F0. Puesta en marcha (primer día)**
- [ ] Aceptar la invitación al repo `javierRock/SoftwareTextil` y al Project "SoftwareTextil — Mejora de calidad".
- [ ] `git config user.name "Fernando Gamma"` y `git config user.email <correo de su cuenta GitHub>`. **Sin esto los commits no le cuentan.**
- [ ] `make deps && make db-up`, `python manage.py migrate`, `python manage.py sembrar_demo`, y levantar la app (ver README §10).
- [ ] Agregarse en la tabla del README §1 como responsable de **Despachos** (primer commit, `docs: agregar a Fernando al equipo. Fix #N`).

**F1. Dockerfile de la aplicación** (`Dockerfile`, `.dockerignore`, `pyproject.toml`)
- [ ] Multi-stage: (1) `node:22` → `npm ci && npm run build` en `frontend/inventario`; (2) `python:3.11-slim` + `uv sync --locked --no-dev`, copiar `apps/ config/ templates/ static/ manage.py` y el `dist/` del front.
- [ ] Agregar `gunicorn` a las dependencias; `CMD gunicorn config.wsgi -b 0.0.0.0:8000`, con `DJANGO_SETTINGS_MODULE=config.settings.prod` (exige `DJANGO_SECRET_KEY` y `ALLOWED_HOSTS`, ver `config/settings/prod.py`).
- [ ] Script de entrada: `migrate`, `collectstatic --noinput` y luego gunicorn.

**F2. Servicio `web` en `docker-compose.yml`** con `depends_on: db (service_healthy)`, variables de `.env.example` y puerto `8083:8000`.

**F3. Etapas en `Jenkinsfile`** (reemplazan "Run Published Application", que usa `runserver`)
- [ ] `Docker Build`: `docker build -t softwaretextil:${BUILD_NUMBER} -t softwaretextil:latest .`
- [ ] `Docker Deploy`: `docker compose -p softwaretextil-jenkins up -d web`, esperar `curl --fail http://127.0.0.1:8083/` y `sembrar_demo` dentro del contenedor.
- [ ] En `post { always }`: `docker compose ... down`.

**F4. Módulo Despachos** (`apps/ventas/despachos/`)
- [ ] Colección Postman `despachos` (ver la sección "Postman" más abajo).
- [ ] Filas de Despachos en la tabla de smells (por ejemplo: `ventas.despachos` depende de `inventario.infrastructure.repositories`).

**F5. Documentar** "Despliegue con Docker" en el README (§10 y la sección nueva de CI/CD).

### Angelo Quispe — Pedidos/Carrito + integración del pipeline (criterios 1, 2, 4, 8)
- [ ] **A1.** Revisar y fusionar **PR #46** (`refactor/code-quality`): Sonar con `RUN_SONAR=true` y Quality Gate.
- [ ] **A2.** Agregar al `Jenkinsfile`: `triggers { githubPush() }` y, como respaldo, `pollSCM('H/5 * * * *')`. Configurar el webhook de GitHub hacia Jenkins (si Jenkins es local: ngrok o solo `pollSCM`).
- [ ] **A3.** Crear la etapa `API Tests (Postman)`: `npx newman run tests/api/postman/<modulo>.postman_collection.json -e tests/api/postman/jenkins.postman_environment.json -r cli,junit --reporter-junit-export build/reports/newman-<modulo>.xml` para cada colección, y publicarlas con `junit`.
- [ ] **A4.** JMeter: `tests/performance/softwaretextil.jmx` (login + `GET /api/prendas/` + `GET /api/stock/`; 20 hilos, ramp-up de 10 s, aserciones de 200 y < 2 s). Etapa `Performance`: `docker run --rm --network host -v $PWD:/w justb4/jmeter -n -t /w/tests/performance/softwaretextil.jmx -l /w/build/reports/jmeter.jtl -e -o /w/build/reports/jmeter-html` y archivar el reporte.
- [ ] **A5.** Colección Postman `pedidos` (carrito + pedidos).
- [ ] **A6.** Smells de Pedidos/Carrito en la tabla.
- [ ] **A7.** Al final, PR `dev` → `main` y crear el **GitHub Release `v1.0.0`** (Project → Issues → Commits → Release).

### Javier Peñalva — Pagos + Seguridad (criterio 9)
- [ ] **J1.** Etapa `Security (OWASP ZAP)`: `docker run --rm --network host -v $PWD/build/reports:/zap/wrk ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://127.0.0.1:8083 -r zap.html -J zap.json -I` (con `-I` las advertencias no rompen el build) y archivar el reporte.
- [ ] **J2.** Opcional: `zap-api-scan.py` usando el `openapi.yaml` de Lizzy.
- [ ] **J3.** Colección Postman `pagos`.
- [ ] **J4.** Smells de Pagos y corrección de hallazgos ZAP *High/Medium* (headers de seguridad en `config/settings/prod.py`).

### Lizzy Huayhua — Catálogo + OpenAPI/Swagger (Práctica 8 D, README)
- [ ] **L1.** Resolver y fusionar **PR #72** (`refactor/catologo-lizzy`, 21 commits de atraso: primero hacer rebase sobre `dev`).
- [ ] **L2.** Agregar `drf-spectacular`: `INSTALLED_APPS`, `DEFAULT_SCHEMA_CLASS` en `REST_FRAMEWORK` (`config/settings/base.py`) y las rutas `api/schema/`, `api/docs/` (Swagger UI) y `api/redoc/` en `config/urls.py`. Esas rutas ya quedan fuera del *fallback* de la SPA porque empiezan con `api/`.
- [ ] **L3.** Exportar `docs/api/openapi.yaml` (`python manage.py spectacular --file docs/api/openapi.yaml`) y agregar un paso en `make check` que valide que se genera sin errores.
- [ ] **L4.** README: nueva sección **"Módulos y servicios REST"** (módulo + propósito, tabla Método/URL/Parámetros, modelos o agregados clave, enlace a Swagger).
- [ ] **L5.** Colección Postman `catalogo`.
- [ ] **L6.** Smells de Catálogo.

### Carlos Gutierrez — Usuarios/Auth + JWT (Práctica 8 C.2)
- [ ] **C1.** Colección Postman `usuarios` y el **environment** compartido `tests/api/postman/{local,jenkins}.postman_environment.json` (`base_url`, `password_demo`, `token`). La request `Login` guarda el token: `pm.environment.set("token", pm.response.json().token)`.
- [ ] **C2.** Migrar a JWT con `djangorestframework-simplejwt`: `/api/auth/login/` devuelve `access` y `refresh`, más `/api/auth/refresh/`. Mantener el campo `token` en la respuesta para no romper el frontend (`frontend/inventario/src/auth`) ni las pruebas (`tests/test_usuarios_auth.py`, `tests/usuarios/`).
- [ ] **C3.** Smells de Usuarios (por ejemplo: `catalogo`, `inventario` y `ventas` importan `usuarios.presentation.authentication/permissions`; mover esos imports a `compartido`).
- [ ] **C4.** Si C2 no llega a tiempo, documentarlo como smell con estrategia de rediseño. No afecta la nota del parcial.

### Alejandro Condori — Inventario + Pruebas funcionales (criterio 6)
- [ ] **E1.** `tests/funcionales/` con **pytest + selenium** (agregar `selenium` al grupo `dev`), Firefox o Chrome headless y Page Objects. Casos: login de admin, listar catálogo, registrar movimiento de stock y ver alerta de stock bajo.
- [ ] **E2.** Marcar esas pruebas con `@pytest.mark.funcional` y excluirlas del `pytest` normal (`addopts = "-m 'not funcional'"` en `pyproject.toml`) para que `make test` no necesite navegador.
- [ ] **E3.** Etapa `Functional Tests (Selenium)` contra el contenedor (`BASE_URL=http://127.0.0.1:8083`): `uv run pytest -m funcional --junitxml=build/reports/selenium.xml`, publicada con `junit`.
- [ ] **E4.** Colección Postman `inventario`.
- [ ] **E5.** Smell de inventario: `inventario` importa `catalogo.infrastructure.repositories`. Rediseño: depender solo de `catalogo.domain.repositorios` (puerto) y recibir la implementación por inyección.

## Postman (aplica a todos, Práctica 8 C)

- Carpeta: `tests/api/postman/`. **Una colección por módulo**, **una carpeta por feature** (controlador) y **una request por escenario** (éxito y error).
- Cada request con un comentario BDD y estas aserciones:
  ```js
  // GIVEN un admin autenticado  WHEN POST {{base_url}}/api/prendas/  THEN 201 y devuelve id
  pm.test("Status 201", () => pm.response.to.have.status(201));
  pm.test("Devuelve id", () => pm.expect(pm.response.json().id).to.exist);
  pm.test("Responde en < 2s", () => pm.expect(pm.response.responseTime).to.be.below(2000));
  ```
- Header común: `Authorization: Bearer {{token}}`. Usuarios demo: `admin`, `inventario` y `cliente`, con la contraseña `{{password_demo}}`.
- Mínimo **4 escenarios por módulo** (2 de éxito y 2 de error: 400/401/403/404).
- Exportar en formato v2.1 y probar en local con `npx newman run ...` antes del PR.

## Tabla de smells (Práctica 8 §7) — `docs/rediseno/smells.md`

Columnas: Categoría (SOLID/DDD/Clean) | Descripción | Módulo | Responsable | Prioridad | Estrategia de rediseño.
Casos ya detectados en el código para empezar:

| Categoría | Descripción | Módulo | Resp. | Prioridad | Estrategia |
|---|---|---|---|---|---|
| DDD / Clean | `inventario` importa `catalogo.infrastructure.repositories` | Inventario | Alejandro | Alta | Depender del puerto `catalogo.domain.repositorios` + inyección |
| DDD / Clean | `ventas` importa `inventario.infrastructure.repositories` | Pedidos / Despachos | Angelo / Fernando | Alta | Interfaz pública del módulo inventario (servicio de aplicación) |
| DDD | FK que cruzan contextos (`ventas.variante`, `inventario.variante` → catálogo) | Ventas / Inventario | Angelo / Alejandro | Media | Referenciar por ID (`variante_id`) y pedir datos vía servicio |
| Clean / DIP | Módulos importan `usuarios.presentation.authentication/permissions` | Usuarios | Carlos | Media | Mover autenticación y permisos a `compartido.presentation` |
| Clean / Seguridad | Sesión con estado en BD en vez de token sin estado | Usuarios | Carlos | Media | JWT (simplejwt) |
| Clean | `sembrar_demo` (usuarios) importa modelos de catálogo e inventario | Usuarios | Carlos | Baja | Mover el comando a `compartido` o usar los servicios de cada módulo |

Cada integrante agrega al menos 1–2 filas más de su módulo (revisión manual + SonarQube del PR #46).

## Orden sugerido

| Fase | Fecha | Tareas | Bloquea a |
|---|---|---|---|
| **0. Hoy** | 13/12 | Crear todas las issues de este plan en el Project (Angelo). Fernando hace F0. Fusionar PR #46 (A1) y PR #72 (L1). Trigger en Jenkins (A2). Guardar este plan en `docs/` | Todo |
| **1. Parcial** | 14/12 | Presentar el estado. Fernando arranca F1 (Dockerfile) | — |
| **2. Base de pruebas** | 14–15/12 | F1–F3 Docker (Fernando) · C1 environment + colección de usuarios (Carlos) · L2–L3 OpenAPI (Lizzy) | F3 bloquea E3, J1 y A4; C1 bloquea las demás colecciones |
| **3. Etapas del pipeline** | 15–16/12 | Colecciones Postman de todos + A3 newman · J1 ZAP · A4 JMeter · E1–E3 Selenium | — |
| **4. Rediseño** | 16–17/12 | C2 JWT · E5 y otros smells de alta prioridad · tabla de smells completa | — |
| **5. Cierre** | 17/12 | README (L4, F5, sección de etapas CI/CD con capturas de Jenkins) · `dev` → `main` · Release `v1.0.0` (A7) · diapositivas finales | Entrega |
| **Entrega** | 18/12 | Repo, URL del Project y commits como evidencia, `openapi.yaml`, reportes de Jenkins | — |

Si falta tiempo, priorizar en este orden (más puntos por menos esfuerzo):
**A1 → A2 → F1–F3 → Postman + A3 → J1 → A4 → E1–E3 → L2 → JWT**.

## Pipeline Jenkins final (orden de etapas)

`Checkout → Tool Check → Database → Build (make build) → Test & Quality (pytest + junit) → SonarQube + Quality Gate → Package → Docker Build → Docker Deploy → API Tests (newman) → Functional (Selenium) → Performance (JMeter) → Security (ZAP)`
y en `post`: archivar `build/reports/**` y `docker compose down`.

Archivos principales: `Jenkinsfile`, `Dockerfile` (nuevo), `docker-compose.yml`, `pyproject.toml`,
`config/settings/base.py`, `config/urls.py`, `tests/api/postman/` (nuevo), `tests/performance/` (nuevo),
`tests/funcionales/` (nuevo), `docs/api/openapi.yaml` (nuevo), `docs/rediseno/smells.md` (nuevo), `README.md`.

## Verificación

1. En local: `make build` y `make test` en verde (cobertura ≥ 85 %).
2. `docker compose up -d --build web`, luego `curl -f http://127.0.0.1:8083/` y abrir `http://127.0.0.1:8083/api/docs/` (Swagger).
3. `npx newman run tests/api/postman/<modulo>.postman_collection.json -e tests/api/postman/local.postman_environment.json`: todas las aserciones pasan.
4. `uv run pytest -m funcional` con la app levantada: las pruebas Selenium pasan.
5. Hacer un commit en `dev` y comprobar que Jenkins se dispara solo y que todas las etapas quedan en verde, con reportes JUnit, JMeter, ZAP y Sonar archivados.
6. GitHub: cada issue cerrada por un commit `Fix #N`; Fernando aparece en *Insights → Contributors*; existe el Release `v1.0.0` en `main`.

## Primer paso al aprobar este plan

Crear la rama `docs/plan-parcial3` desde `dev`, guardar este contenido en
`docs/plan-parcial3.md`, hacer commit y abrir un PR a `dev`. No se toca código hasta
que el equipo confirme el reparto.
