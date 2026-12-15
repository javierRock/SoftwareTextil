# Plan de trabajo — Parcial 3 (Proyecto Final) + Práctica 8 · SoftwareTextil

El diagnóstico y las tareas de este documento corresponden a la planificación inicial. La [validación de la entrega](refactoring/evidencias/entrega-final/README.md) contiene el resultado observado para la revisión candidata.

> **Base del plan:** rama `refactor/code-quality` (PR #46, último commit `1a27eb1`).
> Todo el trabajo nuevo parte de esa rama ya integrada en `dev`.

## 1. Contexto

- **Parcial 3:** 14/12/2026 · **Entregables:** 18/12/2026. Se califica con la rúbrica
  técnica de 11 criterios (**21 pts**).
- `refactor/code-quality` es la versión más avanzada del proyecto: 22 commits por
  delante de `dev` y 0 por detrás. Su PR #46 está **MERGEABLE**, con CI en verde, y
  Jenkins ya la ejecutó con éxito (build #5, 412 pruebas Python y 6 de Node).
- La **Práctica 8** pide: tabla de *design/architectural smells* con estrategia de
  rediseño, pruebas BDD en Postman, OpenAPI/Swagger, JWT, y evidencia en GitHub
  Project + commits.
- **Fernando Gamma** se unió al final y aún **no tiene commits**. Se le asigna el
  **módulo Despachos** (incluido el refactor Q-10 de la matriz) y la **entrega con Docker**.

## 2. Qué ya aporta `refactor/code-quality`

| Aporte | Dónde | Criterio |
|---|---|---|
| Jenkinsfile con etapas Checkout → Construcción → PostgreSQL de pruebas → Pruebas automatizadas → Distribución verificable → **SonarQube y Quality Gate** (activado por defecto) | `Jenkinsfile` | 3, 4, 5 |
| Reportes JUnit de Pytest y Node, cobertura XML y LCOV para Sonar | `Makefile` (`reportes`, `frontend-reportes`) | 5 |
| SonarQube local 9.9.7 y `sonar-project.properties` | `compose.sonar.yml` | 4 |
| **Matriz de smells** con 25 filas (Q/A/S): responsable, prioridad, duración y estrategia | `docs/refactoring/matriz.md` | Práctica 8 |
| Reparto por integrante, Kanban, trazabilidad entre issues y commits, evidencias antes/después de Sonar | `docs/refactoring/` | 10, Práctica 8 |
| Refactors de pedidos, usuarios, catálogo, ventas, rutas y frontend | `apps/`, `frontend/` | Práctica 8 |

## 3. Hallazgos que hay que corregir

1. **14 issues cerradas sin código.** Las issues #48, #50, #53, #54, #55, #56, #57, #58,
   #62, #66, #67, #69, #70 y #71 están **CLOSED** en GitHub, pero en la matriz figuran
   como **TO-DO** y no tienen commit. Si el profesor revisa la trazabilidad, se nota.
   → **Reabrirlas** (o marcarlas *Not planned* con justificación) y moverlas a TO-DO en el Project.
2. **No hay disparo automático.** El Jenkinsfile no tiene `triggers`; el job se ejecuta a mano (criterio 2).
3. **No hay etapa que levante la app.** Esta rama quitó "Run Published Application",
   así que newman, Selenium, JMeter y ZAP no tienen contra qué correr. El despliegue
   con Docker (Fernando) es **prerrequisito** de esas etapas.
4. **El puerto de Sonar no coincide.** `compose.sonar.yml` publica por defecto en `9007`,
   pero el Jenkinsfile y la documentación usan `9000`. Hay que unificarlo
   (`SONAR_LOCAL_PORT=9000` o cambiar el default).
5. **`timeout(time: 20, unit: 'MINUTES')`** no alcanzará cuando se sumen Docker, newman,
   Selenium, JMeter y ZAP. Subirlo a 45 minutos.
6. **PR #72 (Lizzy) tiene conflictos** con esta rama: los dos tocan la validación de
   `apps/catalogo/application/services.py`. Su commit "agrupar datos comerciales"
   resuelve **Q-07 (#53)**.
7. **La matriz no tiene architectural smells.** Todas las filas son de código; falta
   el acoplamiento entre módulos y la columna "Categoría SOLID/DDD/Clean" que pide la Práctica 8.
8. **Las pruebas Selenium** de `lab06/selenium-create-product` prueban otro proyecto
   (`springbootwebapp`). No sirven para el criterio 6.
9. **`main` está 178 commits por detrás** de `dev`.
10. **Todavía falta:** Postman, OpenAPI, JMeter, ZAP, Dockerfile y JWT.

## 4. Rúbrica: estado con `refactor/code-quality` integrado

| # | Criterio (pts) | Con la rama | Falta | Responsable |
|---|---|---|---|---|
| 1 | Repositorio (2) | 1–2 | `dev` → `main`; README con secciones OpenAPI y CI/CD | Angelo, Lizzy |
| 2 | Pipeline CI/CD (2) | 1 | `triggers { pollSCM / githubPush }` + webhook | Angelo |
| 3 | Construcción automática (2) | **2 ✅** | — | — |
| 4 | Análisis estático (2) | **2 ✅** | Unificar el puerto de Sonar (hallazgo 4) | Javier |
| 5 | Pruebas unitarias (2) | **2 ✅** | Mantener la cobertura ≥ 85 % | Todos |
| 6 | Pruebas funcionales (2) | 0 | Selenium (pytest) contra la SPA + etapa | Alejandro |
| 7 | Pruebas de API (2) | 0 | Postman BDD por módulo + etapa newman | Todos (Angelo integra) |
| 8 | Rendimiento (2) | 0 | JMeter + etapa | Angelo |
| 9 | Seguridad (2) | 0 | OWASP ZAP + etapa | Javier |
| 10 | Gestión de issues (1) | 1 ✅ | Reabrir las issues mal cerradas (hallazgo 1) | Todos |
| 11 | Entrega con Docker (2) | 0 | Dockerfile + etapas de imagen y despliegue | **Fernando** |

**Hoy: ≈11/21 · Meta: 21/21.**

## 5. Reparto por integrante

Reglas para todos:
- **1 issue por tarea** en el [Project](https://github.com/users/javierRock/projects/2/views/1) (TO-DO → CURRENT ITERATION → IN PROGRESS → FIX VALIDATION → DONE), con checklist.
- Rama `feature/<tarea>-<nombre>` desde `dev` (ya con el PR #46 integrado).
- Commits con `Fix #N` y PR a `dev`. Solo se cierra la issue **cuando hay commit**.
- Actualizar la fila correspondiente en `docs/refactoring/matriz.md` y `docs/refactoring/trazabilidad.md`.

### Fernando Antonio Gama Llicahua (`soul0178`) — Despachos + Entrega con Docker (criterio 11)
**F0. Puesta en marcha (primer día)**
- [ ] Aceptar la invitación al repo y al Project. Pedirle a Javier (dueño del repo) que lo agregue como colaborador.
- [ ] `git config user.name "Fernando Antonio Gama Llicahua"` y `git config user.email <correo de su cuenta GitHub>`.
- [ ] `make deps`, `docker compose up -d db`, `uv run python manage.py migrate`, `uv run python manage.py sembrar_demo`, `uv run python manage.py runserver` (README §10). Contraseña demo: `Zuren2026!`.
- [ ] Primer commit: agregarse en la tabla del README §1 como responsable de **Despachos** y crear `docs/refactoring/reparto/<usuario-github>.md`.

**F1. Dockerfile** (`Dockerfile`, `.dockerignore`, `pyproject.toml`, `uv.lock`)
- [ ] Multi-stage: (1) `node:22` → `npm ci && npm run build` en `frontend/inventario`; (2) `python:3.11-slim` + `uv sync --locked --no-dev`, copiar `apps/ config/ templates/ static/ manage.py` y el `frontend/inventario/dist/`.
- [ ] Agregar `gunicorn` (`uv add gunicorn`). `CMD gunicorn config.wsgi -b 0.0.0.0:8000` con `DJANGO_SETTINGS_MODULE=config.settings.prod`, que exige `DJANGO_SECRET_KEY` y `ALLOWED_HOSTS` (ver `config/settings/prod.py`).
- [ ] `docker-entrypoint.sh`: `migrate`, `collectstatic --noinput` y luego gunicorn.

**F2. Servicio `web` en `docker-compose.yml`**: `build: .`, `depends_on: db: condition: service_healthy`, variables de `.env.example` y puerto `8083:8000`.

**F3. Etapas en el `Jenkinsfile`**, después de "SonarQube y Quality Gate"
- [ ] `Imagen Docker`: `docker build -t softwaretextil:${BUILD_NUMBER} -t softwaretextil:latest .`
- [ ] `Despliegue Docker`: `docker compose -p textil-app up -d --wait db web`, luego `curl --retry 10 --retry-connrefused --fail http://127.0.0.1:8083/` y `docker compose -p textil-app exec -T web python manage.py sembrar_demo`.
- [ ] En `cleanup`: `docker compose -p textil-app down --volumes`.
- [ ] Subir el `timeout` a 45 minutos (hallazgo 5).

**F4. Módulo Despachos**
- [ ] **Q-10 (#56, reasignada desde Javier)**: aislar la confirmación del despacho y el descuento de reservas en `apps/ventas/despachos/application/services.py:88`, conservando la transacción. Usar TDD con `tests/despachos/test_servicio_despachos_mocks.py`.
- [ ] **ARQ-02**: despachos depende de `inventario.infrastructure.repositories` (sección 6).
- [ ] Colección Postman `despachos` (sección 7).

**F5.** README: sección "Despliegue con Docker".

### Angelo Quispe — Pedidos/Carrito + integración del pipeline (criterios 1, 2, 7, 8)
- [ ] **A1.** Mover a DONE las tareas del PR #46 que están en FIX VALIDATION, revisar el PR y **fusionarlo en `dev`**. Luego avisar al equipo para que todos actualicen su `dev`.
- [ ] **A2.** Reabrir las 14 issues mal cerradas (hallazgo 1) y reasignar #56 a Fernando.
- [ ] **A3.** En el `Jenkinsfile`: `triggers { pollSCM('H/5 * * * *') }` (y `githubPush()` si Jenkins es accesible desde GitHub). Documentarlo en `docs/refactoring/pipeline-jenkins.md`.
- [ ] **A4.** Etapa `Pruebas de API` (después de "Despliegue Docker"): `npx --yes newman run tests/api/postman/<modulo>.postman_collection.json -e tests/api/postman/jenkins.postman_environment.json -r cli,junit --reporter-junit-export build/reports/newman-<modulo>-junit.xml` por cada colección. El `junit 'build/reports/*junit.xml'` existente ya las publica.
- [ ] **A5.** `tests/performance/softwaretextil.jmx`: login + `GET /api/prendas/` + `GET /api/stock/`, 20 hilos, ramp-up de 10 s, aserciones de 200 y < 2000 ms. Etapa `Rendimiento`: `docker run --rm --network host -v "$PWD:/w" justb4/jmeter -n -t /w/tests/performance/softwaretextil.jmx -l /w/build/reports/jmeter.jtl -e -o /w/build/reports/jmeter-html`.
- [ ] **A6.** Colección Postman `pedidos` (carrito + pedidos) y la fila **ARQ-01** (ventas → inventario).
- [ ] **A7.** Cierre: PR `dev` → `main` y GitHub Release **`v1.0.0`**.

### Javier Peñalva — Pagos + Seguridad + calidad de la construcción (criterios 4, 9)
- [ ] **J1.** Etapa `Seguridad (OWASP ZAP)`: `docker run --rm --network host -v "$PWD/build/reports:/zap/wrk" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://127.0.0.1:8083 -r zap.html -J zap.json -I`.
- [ ] **J2.** Unificar el puerto de SonarQube (hallazgo 4).
- [ ] **J3.** **A-04 (#62, Alta)**: corregir los 58 diagnósticos de Ruff, para que `make check` estricto vuelva a correr en Jenkins.
- [ ] **J4.** **Q-11 (#57)**: operaciones explícitas de consulta normal y con bloqueo en `apps/ventas/pagos/application/services.py:121`.
- [ ] **J5.** Colección Postman `pagos`. Corregir los hallazgos *High/Medium* de ZAP (headers de seguridad en `config/settings/prod.py`).

### Lizzy Huayhua — Catálogo + OpenAPI/Swagger (Práctica 8 D, README)
- [ ] **L1.** Hacer rebase del **PR #72** sobre `dev` (que ya incluye el #46) y resolver el conflicto en `apps/catalogo/application/services.py`: conservar el `_validar_clasificacion` de Q-06 y el objeto de datos comerciales de Q-07. Cerrar **#53 (Q-07)** con ese commit y asignarse #52 y #53 (cuenta `Lizzy354`).
- [ ] **L2.** `drf-spectacular`: agregarlo a `INSTALLED_APPS`, poner `DEFAULT_SCHEMA_CLASS` en `REST_FRAMEWORK` (`config/settings/base.py`) y crear las rutas `api/schema/`, `api/docs/` y `api/redoc/` en `config/urls.py`, antes del *fallback* de la SPA.
- [ ] **L3.** Generar `docs/api/openapi.yaml` (`manage.py spectacular --file docs/api/openapi.yaml --validate`) y agregar `--validate` a `make django-check`.
- [ ] **L4.** README: sección **"Módulos y servicios REST"** (módulo + propósito, tabla Método/URL/Parámetros, agregados clave, enlace a Swagger).
- [ ] **L5.** Colección Postman `catalogo` y la fila **ARQ-03** (catálogo → `inventario.models`).

### Carlos Gutierrez — Usuarios/Auth + JWT (Práctica 8 C.2)
- [ ] **C1.** Environment compartido `tests/api/postman/{local,jenkins}.postman_environment.json` (`base_url`, `password_demo`, `token`) y la colección `usuarios`. Su request **Login** guarda el token con `pm.environment.set("token", pm.response.json().token)`. **Es la primera tarea de Postman: las demás colecciones dependen de ella.**
- [ ] **C2.** **Q-04 (#50, Alta)**: rollback si falla el guardado de la contraseña. **Q-02 (#48)**: políticas de contraseña y reloj inyectables.
- [ ] **C3.** JWT con `djangorestframework-simplejwt`: `access`/`refresh` y `/api/auth/refresh/`. Mantener el campo `token` en la respuesta para no romper `frontend/inventario/src/auth` ni `tests/test_usuarios_auth.py`.
- [ ] **C4.** S-04 (#66), S-07 (#69) y S-09 (#71) si se reabren. Fila **ARQ-04** (los módulos importan `usuarios.presentation.*`).

### Alejandro Condori (`novato-intlgnt`) — Inventario + Pruebas funcionales (criterio 6)
- [ ] **E1.** `tests/funcionales/` con **pytest + selenium** (`uv add --dev selenium`), navegador headless y Page Objects. Casos: login de admin, listar catálogo, registrar movimiento de stock, ver alerta de stock bajo.
- [ ] **E2.** Marcador `funcional` en `pyproject.toml` y `addopts = "-m 'not funcional'"`, para que `make reportes` siga sin necesitar navegador.
- [ ] **E3.** Etapa `Pruebas funcionales`: `BASE_URL=http://127.0.0.1:8083 uv run --locked pytest -m funcional --junitxml=build/reports/selenium-junit.xml`.
- [ ] **E4.** Colección Postman `inventario` y la fila **ARQ-01** (inventario → `catalogo.infrastructure`).
- [ ] **E5.** Pendientes de la matriz, por prioridad: Q-08 (#54), Q-12 (#58), S-08 (#70), Q-09 (#55).

## 6. Ampliar la matriz (Práctica 8 §7) en `docs/refactoring/matriz.md`

- Agregar la columna **Categoría (SOLID / DDD / Clean Architecture)** a las filas existentes.
- Agregar las filas **ARQ** de *architectural smells*, detectadas en el código de esta rama:

| ID | Categoría | Componente | Resp. | Prioridad | Descripción | Estrategia de rediseño |
|---|---|---|---|---|---|---|
| ARQ-01 | DDD / Clean (dependencia entre contextos) | Inventario, Ventas | Alejandro, Angelo | Alta | `inventario` importa `catalogo.infrastructure.repositories/models`; `ventas` importa `inventario.infrastructure.repositories` y `inventario.models` | Depender solo de los puertos `*.domain.repositorios` o de un servicio público del módulo; inyectar la implementación |
| ARQ-02 | DDD (límite de agregado) | Despachos | Fernando | Media | Confirmar un despacho escribe directamente en inventario (stock y movimientos) | Pasar por la interfaz pública de inventario o un evento de dominio "DespachoConfirmado" |
| ARQ-03 | DDD (datos compartidos) | Catálogo, Inventario, Ventas | Lizzy | Media | FK que cruzan contextos (`ventas` / `inventario` → `catalogo.variante`) y `catalogo` importa `inventario.models` | Referenciar por `variante_id` y consultar vía servicio. Documentar como paso hacia separar las BD |
| ARQ-04 | Clean / DIP | Usuarios → todos | Carlos | Media | `catalogo`, `inventario` y `ventas` importan `usuarios.presentation.authentication/permissions` | Mover autenticación y permisos a `compartido.presentation` |
| ARQ-05 | Clean / Seguridad | Usuarios | Carlos | Media | Token opaco con estado en la tabla de sesiones | JWT sin estado (simplejwt) |
| ARQ-06 | Clean (dependencia oculta) | Usuarios | Carlos | Baja | El comando `sembrar_demo` importa modelos de catálogo e inventario | Moverlo a `compartido` o usar los servicios de cada módulo |

## 7. Postman (aplica a todos, Práctica 8 C)

- Carpeta `tests/api/postman/`: **una colección por módulo**, **una carpeta por feature** (controlador) y **una request por escenario**.
- Mínimo **4 escenarios por módulo**: 2 de éxito y 2 de error (400/401/403/404).
- Header común `Authorization: Bearer {{token}}`. Usuarios demo: `admin`, `inventario` y `cliente`, con `{{password_demo}}`.
- Plantilla de *Post-response*:
  ```js
  // GIVEN un admin autenticado  WHEN POST {{base_url}}/api/prendas/  THEN 201 y devuelve id
  pm.test("Status 201", () => pm.response.to.have.status(201));
  pm.test("Devuelve id", () => pm.expect(pm.response.json().id).to.exist);
  pm.test("Responde en < 2s", () => pm.expect(pm.response.responseTime).to.be.below(2000));
  ```
- Exportar en formato v2.1 y probar en local con `npx newman run ...` antes del PR.

| Colección | Responsable | Endpoints |
|---|---|---|
| usuarios (+ environment) | Carlos | `/api/auth/login/`, `/api/auth/perfil/`, `/api/usuarios/`, `/api/roles/` |
| catalogo | Lizzy | `/api/prendas/`, `/api/variantes/`, `/api/categorias/`, `/api/tipos-producto/` |
| inventario | Alejandro | `/api/stock/`, `/api/movimientos/` |
| pedidos | Angelo | `/api/ventas/carritos/`, `/api/ventas/pedidos/` |
| pagos | Javier | `/api/ventas/pagos/` |
| despachos | Fernando | `/api/ventas/despachos/` |

## 8. Pipeline final (sobre el Jenkinsfile de esta rama)

```
Checkout → Construcción → PostgreSQL de pruebas → Pruebas automatizadas
→ Distribución verificable → SonarQube y Quality Gate                  (ya existen)
→ Imagen Docker → Despliegue Docker                                     (Fernando)
→ Pruebas de API (newman)                                               (Angelo)
→ Pruebas funcionales (Selenium)                                        (Alejandro)
→ Rendimiento (JMeter)                                                  (Angelo)
→ Seguridad (OWASP ZAP)                                                 (Javier)
post: archivar build/reports/** · cleanup: compose down (BD de pruebas y app)
```
Con `triggers { pollSCM(...) }` y `timeout` de 45 minutos.

## 9. Orden sugerido

| Fase | Fecha | Tareas | Desbloquea |
|---|---|---|---|
| **0. Hoy** | 13/12 | A1 fusionar el PR #46 en `dev` · A2 reabrir issues y reasignar #56 · F0 Fernando · A3 trigger · J2 puerto de Sonar | Todo |
| **1. Parcial** | 14/12 | Presentar: pipeline actual (build #5), Sonar antes/después, matriz, Kanban y este plan | — |
| **2. Base** | 14–15/12 | F1–F3 Docker · C1 environment + usuarios · L1 rebase del PR #72 · L2–L3 OpenAPI | F3 → A4, A5, E3, J1 · C1 → demás colecciones |
| **3. Etapas de prueba** | 15–16/12 | Colecciones de todos + A4 newman · J1 ZAP · A5 JMeter · E1–E3 Selenium | Criterios 6–9 |
| **4. Rediseño** | 16–17/12 | Filas ARQ en la matriz · Q-10 (Fernando) · Q-04 y JWT (Carlos) · A-04 (Javier) · resto de la matriz por prioridad | Práctica 8 |
| **5. Cierre** | 17/12 | README (L4, F5, etapas CI/CD con capturas) · actualizar trazabilidad · `dev` → `main` · Release `v1.0.0` · diapositivas | Entrega |
| **Entrega** | 18/12 | Repo, URL del Project, commits, `openapi.yaml`, matriz y reportes de Jenkins | — |

Si falta tiempo, priorizar (más puntos por menos esfuerzo):
**A1 → A3 → F1–F3 → C1 + Postman + A4 → J1 → A5 → E1–E3 → L2–L3 → ARQ → JWT**.

## 10. Verificación

1. `make build` y `make reportes` en verde (cobertura ≥ 85 %).
2. `docker compose up -d --build web`, luego `curl -f http://127.0.0.1:8083/` y abrir `http://127.0.0.1:8083/api/docs/`.
3. `npx newman run tests/api/postman/<modulo>.postman_collection.json -e tests/api/postman/local.postman_environment.json`: todas las aserciones pasan.
4. Con la app levantada, `uv run pytest -m funcional` pasa.
5. Hacer un commit en `dev` y comprobar que Jenkins arranca solo (pollSCM) y que todas las etapas quedan en verde, con JUnit, Sonar, JMeter y ZAP archivados.
6. GitHub: ninguna issue cerrada sin commit `Fix #N`; Fernando aparece en *Insights → Contributors*; existe el Release `v1.0.0` en `main`.

## 11. Seguimiento en `trabajoFinal`

La rama de integración conserva los cambios de los PR #46 y #72. Catálogo
conserva tanto la validación común de clasificación como el objeto de datos
comerciales. La promoción a `dev` y el release se validan en el PR de entrega.

| Responsable | Issues de la entrega |
| --- | --- |
| Fernando | [F0–F5: #75–#80](https://github.com/javierRock/SoftwareTextil/issues?q=assignee%3Asoul0178+%22Trabajo+Final%22) |
| Angelo | [A1–A7: #81–#87](https://github.com/javierRock/SoftwareTextil/issues?q=assignee%3AAngel-Cs2004+%22Trabajo+Final%22) |
| Javier | [J1, J3 y J4: #88–#90](https://github.com/javierRock/SoftwareTextil/issues?q=assignee%3AjavierRock+%22Trabajo+Final%22) |
| Lizzy | [L1–L6: #91–#96](https://github.com/javierRock/SoftwareTextil/issues?q=assignee%3ALizzy354+%22Trabajo+Final%22) |
| Carlos | [C1–C3: #97–#99](https://github.com/javierRock/SoftwareTextil/issues?q=assignee%3AcarlosGCMP+%22Trabajo+Final%22) |
| Alejandro | [E1–E5: #100–#104](https://github.com/javierRock/SoftwareTextil/issues?q=assignee%3Anovato-intlgnt+%22Trabajo+Final%22) |

La [tabla de smells](rediseno/smells.md), el [contrato OpenAPI](api/openapi.yaml)
y la [guía de Jenkins](refactoring/pipeline-jenkins.md) documentan la entrega.
Cada integrante registra sus propios commits. La revisión y los reportes del
job de Jenkins son la evidencia para mover las tareas a DONE.
