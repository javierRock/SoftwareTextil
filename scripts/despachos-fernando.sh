#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

rama_esperada=feature/despachos-fernando
parche=scripts/patches/despachos-q10.patch

case "${1:-ayuda}" in
    preparar)
        uv sync --locked
        make db-up
        ;;
    aplicar)
        if [[ "$(git branch --show-current)" != "$rama_esperada" ]]; then
            printf 'Cambia primero a %s.\n' "$rama_esperada" >&2
            exit 1
        fi
        if git apply --reverse --check -- "$parche" 2>/dev/null; then
            printf 'El parche de Despachos ya está aplicado.\n'
        else
            git apply --check -- "$parche"
            git apply -- "$parche"
            git status --short
        fi
        ;;
    validar)
        export DB_NAME="${DB_NAME:-software_textil_quality}"
        export DB_USER="${DB_USER:-postgres}"
        export DB_PASSWORD="${DB_PASSWORD:-postgres}"
        export DB_HOST="${DB_HOST:-127.0.0.1}"
        export DB_PORT="${DB_PORT:-55432}"

        make db-up
        rutas=(
            apps/inventario/application
            apps/ventas/despachos
            tests/despachos
            tests/ventas/test_api_despachos.py
        )
        uv run --locked ruff check "${rutas[@]}"
        uv run --locked ruff format --check "${rutas[@]}"
        uv run --locked pytest tests/despachos tests/ventas/test_api_despachos.py
        ;;
    ayuda|-h|--help)
        printf '%s\n' 'Uso: bash scripts/despachos-fernando.sh {preparar|aplicar|validar}'
        ;;
    *)
        printf 'Acción desconocida: %s. Usa --help.\n' "$1" >&2
        exit 2
        ;;
esac
