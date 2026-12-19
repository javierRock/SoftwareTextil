SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := demo
.NOTPARALLEL:

FRONTEND_DIR := frontend/inventario
BUILD_SETTINGS := config.settings.build
DEV_SETTINGS := config.settings.dev
PYTHON := uv run --locked python
PYTEST := uv run --locked pytest
DJANGO_BUILD := DJANGO_SETTINGS_MODULE=$(BUILD_SETTINGS) $(PYTHON) manage.py
NPM := npm --prefix $(FRONTEND_DIR)
REPORT_DIR := build/reports

POSTGRES := bash scripts/postgres-local.sh
APP := bash scripts/serve-local.sh
QUALITY_PROJECT ?= softwaretextil-quality
QUALITY_DB := .local/$(QUALITY_PROJECT)
export DB_NAME ?= software_textil_quality
export DB_USER ?= $(shell id -un)
export DB_PASSWORD ?=
export DB_HOST ?= $(shell cat "$(QUALITY_DB)/socket" 2>/dev/null)
export DB_PORT ?= 5432

# Cada clon conserva sus bases bajo .local/ y usa sockets privados.
DEMO_PROJECT ?= softwaretextil-demo
DEMO_PORT ?= 8083
DEMO_STATE := .local/$(DEMO_PROJECT)
DEMO_DB := $(DEMO_STATE)/postgres
DEMO_ENV = DB_NAME=software_textil_demo DB_USER="$$(id -un)" DB_PASSWORD= DB_PORT=5432 \
	DB_HOST="$$($(POSTGRES) socket "$(DEMO_DB)")"

.PHONY: help prerequisites python-ready node-ready deps python-deps frontend-deps \
	run demo stop status logs demo-url demo-config demo-up \
	db-up db-down db-ready frontend-check frontend frontend-build check lint django-check \
	openapi test quality reportes frontend-reportes static collect-static invalidate-release \
	package release-zip verify-release release-verify build clean

help: ## Muestra los objetivos disponibles.
	@awk 'BEGIN {FS = ":.*## "; printf "Uso: make [objetivo]\nSin objetivo arranca la demostración.\n\n"} /^[a-zA-Z0-9_-]+:.*## / {printf "  %-18s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

prerequisites: python-ready node-ready ## Comprueba las herramientas de construcción y pruebas.
	@command -v git >/dev/null || { echo "Error: instala Git para generar el manifiesto." >&2; exit 1; }
	@printf 'GNU Make: %s\n' "$(MAKE_VERSION)"
	@uv --version
	@printf 'Python seleccionado: '; uv run --no-sync python --version
	@printf 'Node: '; node --version
	@printf 'npm: '; npm --version

python-ready:
	@command -v uv >/dev/null || { echo "Error: instala uv (https://docs.astral.sh/uv/)." >&2; exit 1; }

node-ready:
	@command -v node >/dev/null && command -v npm >/dev/null || \
		{ echo "Error: instala Node.js $(shell cat .node-version) y npm." >&2; exit 1; }
	@node -e 'const [major, minor] = process.versions.node.split(".").map(Number); const compatible = (major === 20 && minor >= 19) || (major === 22 && minor >= 12) || major > 22; if (!compatible) { console.error("Error: Vite requiere Node ^20.19.0 o >=22.12.0; versión actual: " + process.version); process.exit(1); }'

deps: prerequisites python-deps frontend-deps ## Instala dependencias bloqueadas de Python y frontend.

python-deps: python-ready
	uv sync --locked

frontend-deps: node-ready
	$(NPM) ci --ignore-scripts

run: demo-up demo-url ## Inicia la aplicación local y conserva sus datos.

demo: demo-up ## Inicia la aplicación, restablece los datos demo y muestra las URLs.
	$(DEMO_ENV) $(APP) seed . "$(DEMO_STATE)"
	@$(APP) url . "$(DEMO_STATE)"

stop: demo-config ## Detiene el entorno local y conserva sus datos.
	$(APP) stop . "$(DEMO_STATE)"
	$(POSTGRES) stop "$(DEMO_DB)"

status: demo-config ## Muestra el estado de la demo local.
	@$(APP) status . "$(DEMO_STATE)"

logs: demo-config ## Muestra las últimas líneas de Gunicorn y PostgreSQL.
	tail -n 80 "$(DEMO_STATE)/gunicorn.log" "$(DEMO_DB)/postgresql.log"

demo-url: demo-config ## Muestra las URLs del entorno local activo.
	@$(APP) url . "$(DEMO_STATE)"

demo-config:
	@[[ "$(DEMO_PROJECT)" =~ ^[a-z0-9][a-z0-9_-]*$$ ]] || \
		{ echo "Error: DEMO_PROJECT debe comenzar con minúscula o número y usar [a-z0-9_-]." >&2; exit 1; }
	@test "$(DEMO_PROJECT)" != "$(QUALITY_PROJECT)" || \
		{ echo "Error: DEMO_PROJECT y QUALITY_PROJECT deben ser distintos." >&2; exit 1; }
	@port="$(DEMO_PORT)"; \
		[[ "$$port" =~ ^[0-9]{1,5}$$ ]] && (( 10#$$port <= 65535 )) || \
		{ echo "Error: DEMO_PORT debe estar entre 0 y 65535 (0 elige un puerto libre)." >&2; exit 1; }

demo-up: demo-config python-deps frontend-build collect-static
	$(APP) stop . "$(DEMO_STATE)"
	$(POSTGRES) start "$(DEMO_DB)" software_textil_demo
	$(DEMO_ENV) $(APP) start . "$(DEMO_STATE)" "$(DEMO_PORT)"

db-ready: python-ready ## Comprueba la conexión PostgreSQL usada por las pruebas.
	@DJANGO_SETTINGS_MODULE=$(DEV_SETTINGS) PGCONNECT_TIMEOUT=5 $(PYTHON) -c \
		'from django.db import connection; connection.ensure_connection(); print("PostgreSQL disponible para pruebas.")' \
		|| { echo "Error: PostgreSQL no responde. Ejecuta make db-up o configura las variables DB_* de tu servidor de pruebas." >&2; exit 1; }

db-up: ## Levanta la base aislada para calidad y pruebas.
	$(POSTGRES) start "$(QUALITY_DB)" "$(DB_NAME)"

db-down: ## Detiene la base aislada para calidad y pruebas.
	$(POSTGRES) stop "$(QUALITY_DB)"

frontend-check: frontend-deps ## Ejecuta pruebas y lint del frontend.
	$(NPM) test
	$(NPM) run lint

frontend: frontend-check frontend-build ## Valida el frontend y construye la SPA.

frontend-build: frontend-deps ## Instala las dependencias bloqueadas y construye la SPA.
	$(NPM) run build

check: frontend lint django-check ## Valida frontend, Python, Django, migraciones y OpenAPI.

lint: python-ready ## Verifica el estilo del código Python.
	uv run --locked ruff check .
	uv run --locked ruff format --check --exclude '*.md' .

django-check: python-ready ## Comprueba la configuración, las migraciones y OpenAPI.
	$(DJANGO_BUILD) check
	$(DJANGO_BUILD) makemigrations --check --dry-run
	@schema=$$(mktemp); trap 'rm -f "$$schema"' EXIT; \
	    $(DJANGO_BUILD) spectacular \
	        --validate --fail-on-warn --file "$$schema"; \
	    diff -u docs/api/openapi.yaml "$$schema"

openapi: python-ready frontend-build ## Exporta OpenAPI después de construir la SPA.
	mkdir -p docs/api
	$(DJANGO_BUILD) spectacular \
	    --validate --fail-on-warn --file docs/api/openapi.yaml

test: db-ready check ## Ejecuta la suite Python contra PostgreSQL.
	$(PYTEST)

$(REPORT_DIR):
	mkdir -p "$@"

quality: db-up db-ready frontend-build | $(REPORT_DIR) ## Ejecuta la suite y mide la cobertura de Pagos.
	$(PYTEST) --cov=apps/ventas/pagos --cov-branch --cov-report=term-missing \
		--cov-report=xml:$(REPORT_DIR)/coverage-quality.xml --junitxml=$(REPORT_DIR)/pytest-quality-full.xml

reportes: db-ready | $(REPORT_DIR) ## Genera JUnit y cobertura global con la base de pruebas configurada.
	$(PYTEST) --cov --cov-report=term --cov-report=html --cov-report=xml --junitxml=$(REPORT_DIR)/junit.xml

frontend-reportes: node-ready | $(REPORT_DIR) ## Ejecuta la suite Node y genera JUnit y LCOV para CI.
	node --experimental-test-coverage --test-coverage-include='$(FRONTEND_DIR)/src/services/api.js' \
		--test-reporter=spec --test-reporter-destination=stdout \
		--test-reporter=junit --test-reporter-destination=$(REPORT_DIR)/node-junit.xml \
		--test-reporter=lcov --test-reporter-destination=$(REPORT_DIR)/frontend-lcov.info \
		--test $(FRONTEND_DIR)/src/services/*.test.js

static: test collect-static ## Valida y recolecta archivos estáticos.

collect-static: python-ready ## Recolecta los estáticos después de construir la SPA.
	rm -rf build/staticfiles
	$(DJANGO_BUILD) collectstatic --noinput --clear

invalidate-release:
	@rm -f dist/*.zip dist/*.zip.sha256

package: invalidate-release static release-zip ## Valida y genera el ZIP con su manifiesto y checksum.

release-zip: python-ready ## Empaqueta los archivos construidos y genera el checksum.
	$(PYTHON) -m scripts.package_release

verify-release: package release-verify ## Construye y verifica la distribución.

release-verify: python-ready ## Verifica el ZIP existente desde una extracción temporal.
	$(PYTHON) -m scripts.verify_release

build: verify-release ## Ejecuta el proceso completo de construcción automática.
	@echo "Construcción completada. Artefactos disponibles en dist/."

clean: ## Elimina únicamente salidas generadas por la construcción.
	rm -rf build frontend/inventario/dist dist
