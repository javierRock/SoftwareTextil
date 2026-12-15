SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := demo
.NOTPARALLEL:

DOCKER ?= docker
COMPOSE ?= $(DOCKER) compose
FRONTEND_DIR := frontend/inventario
BUILD_SETTINGS := config.settings.build
DEV_SETTINGS := config.settings.dev
PYTHON := uv run --locked python
PYTEST := uv run --locked pytest
DJANGO_BUILD := DJANGO_SETTINGS_MODULE=$(BUILD_SETTINGS) $(PYTHON) manage.py
NPM := npm --prefix $(FRONTEND_DIR)
REPORT_DIR := build/reports

QUALITY_PROJECT ?= softwaretextil-quality
QUALITY_COMPOSE = $(COMPOSE) -p "$(QUALITY_PROJECT)" -f compose.quality.yml
export DB_NAME ?= software_textil_quality
export DB_USER ?= postgres
export DB_PASSWORD ?= postgres
export DB_HOST ?= 127.0.0.1
export DB_PORT ?= 55432

# Dos clones conservan bases y credenciales independientes, aunque se llamen igual.
DEMO_ID := $(shell printf '%s\n' "$(CURDIR)" | cksum | cut -d ' ' -f 1)
DEMO_PROJECT ?= softwaretextil-demo-$(DEMO_ID)
DEMO_PORT ?= 8083
DEMO_ENV = .env.demo-$(DEMO_PROJECT)
# El despliegue no usa la base de pruebas, el .env del desarrollador ni la imagen latest.
DEMO_COMPOSE = env -u DB_PASSWORD -u DJANGO_SECRET_KEY \
	DB_NAME=software_textil DB_USER=postgres DB_PORT=0 WEB_PORT="$(DEMO_PORT)" \
	DJANGO_LOCAL_HTTP=1 ALLOWED_HOSTS=localhost,127.0.0.1 CSRF_TRUSTED_ORIGINS= \
	SOFTWARETEXTIL_IMAGE="softwaretextil:$(DEMO_PROJECT)" \
	$(COMPOSE) --env-file "$(or $(wildcard $(DEMO_ENV)),/dev/null)" \
		-p "$(DEMO_PROJECT)" -f docker-compose.yml
DEMO_ENDPOINT = $(DEMO_COMPOSE) port web 8000
SHOW_DEMO_URLS = endpoint=$$($(DEMO_ENDPOINT)); \
	printf 'SPA:     http://%s/\nSwagger: http://%s/api/docs/\n' "$$endpoint" "$$endpoint"

.PHONY: help prerequisites python-ready node-ready compose-ready deps python-deps frontend-deps \
	run demo stop status logs demo-url demo-config demo-env demo-up \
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

compose-ready:
	@$(COMPOSE) version >/dev/null || { echo "Error: instala Docker con Docker Compose v2 o posterior." >&2; exit 1; }
	@$(DOCKER) info >/dev/null || { echo "Error: inicia Docker y comprueba el acceso al daemon." >&2; exit 1; }

deps: prerequisites python-deps frontend-deps ## Instala dependencias bloqueadas de Python y frontend.

python-deps: python-ready
	uv sync --locked

frontend-deps: node-ready
	$(NPM) ci

run: demo-up demo-url ## Inicia la aplicación local y conserva sus datos.

demo: demo-up ## Inicia la aplicación, restablece los datos demo y muestra las URLs.
	$(DEMO_COMPOSE) exec -T web python manage.py sembrar_demo
	@$(SHOW_DEMO_URLS)

stop: demo-config compose-ready ## Detiene el entorno local y conserva sus volúmenes.
	@if [ -f "$(DEMO_ENV)" ]; then \
		$(DEMO_COMPOSE) down; \
	else \
		echo "No hay un entorno local inicializado para $(DEMO_PROJECT)."; \
	fi

status: demo-config compose-ready ## Muestra los servicios del entorno local.
	$(DEMO_COMPOSE) ps

logs: demo-config compose-ready ## Muestra las últimas líneas de Gunicorn y PostgreSQL.
	$(DEMO_COMPOSE) logs --tail=80 web db

demo-url: demo-config compose-ready ## Muestra las URLs del entorno local activo.
	@$(SHOW_DEMO_URLS)

demo-config:
	@[[ "$(DEMO_PROJECT)" =~ ^[a-z0-9][a-z0-9_-]*$$ ]] || \
		{ echo "Error: DEMO_PROJECT debe comenzar con minúscula o número y usar [a-z0-9_-]." >&2; exit 1; }
	@test "$(DEMO_PROJECT)" != "$(QUALITY_PROJECT)" || \
		{ echo "Error: DEMO_PROJECT y QUALITY_PROJECT deben ser distintos." >&2; exit 1; }
	@port="$(DEMO_PORT)"; \
		[[ "$$port" =~ ^[0-9]{1,5}$$ ]] && (( 10#$$port <= 65535 )) || \
		{ echo "Error: DEMO_PORT debe estar entre 0 y 65535 (0 elige un puerto libre)." >&2; exit 1; }

demo-env: demo-config compose-ready
	@if [ ! -f "$(DEMO_ENV)" ]; then \
		containers=$$($(DOCKER) ps -aq --filter "label=com.docker.compose.project=$(DEMO_PROJECT)"); \
		if [ -n "$$containers" ] || \
			$(DOCKER) volume inspect "$(DEMO_PROJECT)_datos_postgres" >/dev/null 2>&1; then \
			echo "Error: el proyecto Docker ya existe. Recupera $(DEMO_ENV) o elige otro DEMO_PROJECT." >&2; \
			exit 1; \
		fi; \
		command -v openssl >/dev/null || { echo "Error: instala OpenSSL para generar las claves locales." >&2; exit 1; }; \
		umask 077; \
		tmp=$$(mktemp "$(DEMO_ENV).XXXXXX"); trap 'rm -f "$$tmp"' EXIT; \
		password=$$(openssl rand -hex 24); secret=$$(openssl rand -hex 32); \
		printf 'DB_PASSWORD=%s\nDJANGO_SECRET_KEY=%s\n' "$$password" "$$secret" > "$$tmp"; \
		ln "$$tmp" "$(DEMO_ENV)" || test -s "$(DEMO_ENV)"; \
	fi

demo-up: demo-env
	@command -v curl >/dev/null || { echo "Error: instala curl para comprobar la SPA." >&2; exit 1; }
	@if ! $(DEMO_COMPOSE) up -d --build --wait --wait-timeout 90 web; then \
		echo "No se pudo arrancar Compose. Si $(DEMO_PORT) está ocupado, reintenta con DEMO_PORT=0." >&2; \
		$(DEMO_COMPOSE) logs --tail=40 web db >&2 || true; exit 1; \
	fi
	@endpoint=$$($(DEMO_ENDPOINT)); \
		for path in / /static/zuren/assets/app.js /api/docs/; do \
			url="http://$$endpoint$$path"; \
			if ! code=$$(curl --silent --fail --output /dev/null --write-out '%{http_code}' \
				--retry 15 --retry-all-errors --retry-delay 2 --connect-timeout 2 --max-time 5 "$$url") \
				|| [[ "$$code" != 200 ]]; then \
				echo "Error: $$url no respondió HTTP 200 (código: $${code:-sin respuesta})." >&2; \
				$(DEMO_COMPOSE) logs --tail=30 web >&2 || true; \
				exit 1; \
			fi; \
		done

db-ready: python-ready ## Comprueba la conexión PostgreSQL usada por las pruebas.
	@DJANGO_SETTINGS_MODULE=$(DEV_SETTINGS) PGCONNECT_TIMEOUT=5 $(PYTHON) -c \
		'from django.db import connection; connection.ensure_connection(); print("PostgreSQL disponible para pruebas.")' \
		|| { echo "Error: PostgreSQL no responde. Ejecuta make db-up o configura las variables DB_* de tu servidor de pruebas." >&2; exit 1; }

db-up: compose-ready ## Levanta la base aislada para calidad y pruebas.
	$(QUALITY_COMPOSE) up -d --wait db

db-down: compose-ready ## Detiene la base aislada para calidad y pruebas.
	$(QUALITY_COMPOSE) down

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
