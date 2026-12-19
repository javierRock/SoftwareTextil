# Tutorial de construcción automática de SoftwareTextil

## 1. Objetivo

El flujo de construcción automática describe y ejecuta la construcción del sistema mediante
una herramienta automática. SoftwareTextil usa **GNU Make** como punto de
entrada y conserva las herramientas propias de cada parte: `uv` para Python,
`npm ci` y Vite para React, Django para checks y estáticos, y un script Python
para producir y verificar el ZIP final.

Instalar dependencias, ejecutar el servidor y construir son operaciones
distintas. Python no genera aquí un ejecutable nativo: el entregable es una
distribución ZIP que requiere Python, sus dependencias y PostgreSQL.

## 2. Herramientas elegidas

| Herramienta | Función |
| --- | --- |
| GNU Make | Modela etapas, dependencias, orden y fallo inmediato. |
| uv | Selecciona Python 3.11, instala `uv.lock` y ejecuta herramientas Python. |
| npm | `npm ci` reproduce `package-lock.json`. |
| Vite | Compila React, CSS y HTML en `frontend/inventario/dist`. |
| Django | Comprueba configuración/migraciones y ejecuta `collectstatic`. |
| Ruff y pytest | Análisis estático, formato y pruebas Python. |
| PostgreSQL | `make db-up` prepara un clúster nativo aislado para las pruebas. |
| Python estándar | Genera ZIP, manifiesto y SHA-256 sin añadir otra dependencia. |

Maven y CMake son alternativas adecuadas para Java o C/C++; en este proyecto
añadirlos duplicaría la gestión que ya realizan uv, npm y Vite. Un pipeline de
CI tampoco es necesario para esta práctica local.

## 3. Entorno utilizado

La ejecución documentada se realizó en Linux Arch (`Linux 7.1.9-arch1-2`,
x86_64) el 16-09-2026. Versiones observadas:

- GNU Make 4.4.1.
- uv 0.9.10 y Python seleccionado 3.11.15 (`.python-version`: `3.11`).
- Node 26.7.0 y npm 12.0.2. El repositorio fija Node 22.14.0 como versión de
  referencia; ambas satisfacen Vite 7 (`^20.19.0 || >=22.12.0`).
- Vite 7.3.6 resuelto por `package-lock.json`.
- La [guía actual de Jenkins](docs/refactoring/pipeline-jenkins.md) describe
  la configuración nativa del entorno de pruebas y de la demo.

## 4. Instalación y configuración en Arch Linux

Instalar las herramientas del sistema:

```bash
sudo pacman -S --needed git make nodejs npm postgresql unzip curl
```

Instalar uv y Python 3.11:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv python install 3.11
```

La versión concreta recomendada de Node está en `.node-version`. Si se usa un
gestor compatible con ese archivo, seleccionar `22.14.0`; Node 20.19 o cualquier
Node desde 22.12 también satisface el motor declarado por Vite 7.

Comprobar la instalación desde la raíz del repositorio:

```bash
make prerequisites
```

## 5. Clonado y rama

```bash
git clone https://github.com/javierRock/SoftwareTextil.git
cd SoftwareTextil
git switch dev
```

Todos los comandos restantes, salvo los que incluyen un `cd` explícito, se
ejecutan desde `SoftwareTextil/`.

## 6. Variables de entorno y PostgreSQL

Inicia la base aislada que usan `make test`, `make reportes` y `make build`:

```bash
make db-up
```

El build no ejecuta `migrate` ni genera migraciones. `makemigrations --check
--dry-run` solo detecta diferencias. Para ejecutar la aplicación por primera
vez se preparan las tablas de manera explícita. Usa `make demo` o sigue la
[configuración de la base de desarrollo](README.md#backend-y-base-de-datos) antes
de ejecutar `migrate` manualmente:

```bash
uv run python manage.py migrate
```

## 7. Modelo de construcción

Los metadatos `[project]` de `pyproject.toml` definen `software-textil` versión
`1.0.0`. `[tool.software-textil.release]` define ZIP, directorio `dist/` y una
lista explícita de entradas. No se añadió un `build-system` porque `[tool.uv]
package = false` y no se promete un wheel instalable.

El `Makefile` serializa la ejecución con `.NOTPARALLEL` y usa Bash con
`-eu -o pipefail`. La cadena es:

```text
prerequisites → deps → frontend-check → frontend → check
             → db-ready → test → static → package → verify-release → build
```

Django usa `config.settings.build` para `collectstatic`, con `STATIC_ROOT` en
`build/staticfiles`; no se modifican los settings de producción. Vite conserva
la base `/static/zuren/` y produce `assets/app.js`.

## 8. Construcción paso a paso

Para observar cada etapa individualmente:

```bash
make deps
make frontend
make check
make test
make static
make package
make verify-release
```

Para el proceso completo:

```bash
make clean
make build
```

Make detiene el proceso en el primer error y no anuncia éxito ni conserva un
ZIP anterior como resultado nuevo. La preparación de PostgreSQL debe haberse
completado antes.

## 9. Visualización de resultados

Una construcción completa crea:

```text
dist/software-textil-1.0.0.zip
dist/software-textil-1.0.0.zip.sha256
```

Comprobar integridad e inventario:

```bash
cd dist
sha256sum -c software-textil-1.0.0.zip.sha256
unzip -l software-textil-1.0.0.zip
cd ..
```

`RELEASE-MANIFEST.json`, dentro del ZIP, registra proyecto, versión, commit,
estado del árbol, versiones de herramientas e inventario. La ejecución observó
380 entradas y comprobó que `.env`, `.git`, `.venv`, `node_modules`, `media/` y
`db.sqlite3` no estuvieran incluidos. El checksum prueba la integridad de ese
archivo concreto; no implica reproducibilidad byte a byte.

## 10. Extracción y ejecución

El ZIP ya contiene el frontend construido; Node no es necesario para ejecutarlo.

```bash
mkdir -p /tmp/software-textil-release
unzip dist/software-textil-1.0.0.zip -d /tmp/software-textil-release
cd /tmp/software-textil-release
cp .env.example .env  # ajustar a la base de desarrollo ya creada
uv sync --locked --no-dev
uv run --locked --no-dev python manage.py check --settings=config.settings.build
uv run python manage.py migrate
uv run python manage.py runserver
```

PostgreSQL debe estar accesible según `.env`. Esta es una ejecución de
desarrollo; servir estáticos con `DEBUG=False` en producción requiere un
servidor o middleware de estáticos y queda fuera del alcance de la práctica.

## 11. Limpieza, reconstrucción y problemas frecuentes

```bash
make clean
make build
```

`clean` elimina solo `build/`, `frontend/inventario/dist/` y `dist/`. Ejecuta
`make db-down` cuando termines de usar PostgreSQL de pruebas.

- **PostgreSQL no disponible:** verifica que `pg_config --bindir` apunte a una
  instalación que incluya `initdb` y `pg_ctl`, o configura `PG_BINDIR`.
- **Base `software_textil` inexistente:** comprueba la configuración de `.env`
  y que la base de desarrollo exista en el servidor nativo.
- **Vite rechaza Node:** usar una versión que satisfaga `^20.19.0 || >=22.12.0`.
- **Ruff detiene el build:** corregir los errores reportados; no se deben omitir
  reglas ni reducir controles para obtener un resultado verde.
- **`npm ci` informa vulnerabilidades:** revisar `npm audit` por separado; no
  actualizar dependencias mayores automáticamente dentro de esta práctica.
- **pytest no puede crear su base:** conceder `CREATEDB` al usuario local de
  pruebas, nunca apuntar la suite a producción.

## 12. Archivos y documentación oficial

- [Makefile](Makefile)
- [Configuración Python y release](pyproject.toml)
- [Configuración Vite](frontend/inventario/vite.config.js)
- [Settings de construcción](config/settings/build.py)
- [Empaquetador](scripts/package_release.py)
- [Verificador](scripts/verify_release.py)
- [Evidencias](docs/build-automation/evidencias.md)
- [GNU Make](https://www.gnu.org/software/make/manual/)
- [uv: proyectos y sincronización](https://docs.astral.sh/uv/concepts/projects/sync/)
- [npm ci](https://docs.npmjs.com/cli/commands/npm-ci)
- [Vite: build de producción](https://vite.dev/guide/build.html)
- [Django: archivos estáticos](https://docs.djangoproject.com/en/5.2/howto/static-files/)
- [PostgreSQL: `pg_ctl`](https://www.postgresql.org/docs/current/app-pg-ctl.html)
