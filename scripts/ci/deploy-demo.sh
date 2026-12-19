#!/usr/bin/env bash
set -euo pipefail
umask 077

demo="$HOME/.local/share/softwaretextil-demo"
service=softwaretextil-demo.service
url=http://127.0.0.1:8084
check_http="$(dirname "$(realpath "$0")")/../check-http.sh"

if [[ ! -s "$demo/.env" ]]; then
    echo "Configura $demo/.env con la base exclusiva de la demo." >&2
    exit 1
fi
if [[ "$(systemctl --user show "$service" -p LoadState --value)" != loaded ]]; then
    echo "Instala $service como unidad systemd del usuario de Jenkins." >&2
    exit 1
fi

mkdir -p "$demo/releases" "$demo/media"
exec 9>"$demo/deploy.lock"
flock -n 9
candidate=$(mktemp -d "$demo/releases/build-${BUILD_NUMBER:-local}.XXXXXX")
previous=$(readlink "$demo/current" || true)

# Prepara el ZIP en su ubicación definitiva antes de activar el servicio.
uv run --locked python -m scripts.verify_release --destination "$candidate"
ln -s "$demo/.env" "$candidate/.env"
ln -s "$demo/media" "$candidate/media"
(
    cd "$candidate"
    unset DB_HOST DB_PORT DB_NAME DB_USER DB_PASSWORD DJANGO_SECRET_KEY
    export DJANGO_SETTINGS_MODULE=config.settings.prod DJANGO_LOCAL_HTTP=1
    export ALLOWED_HOSTS=127.0.0.1,localhost
    .venv/bin/python manage.py migrate --noinput
    if [[ ! -f "$demo/.demo-initialized" ]]; then
        .venv/bin/python manage.py sembrar_demo
        touch "$demo/.demo-initialized"
    fi
)

activate() {
    ln -s "$1" "$candidate/.current"
    mv -Tf -- "$candidate/.current" "$demo/current"
}

activate "$candidate"
if ! systemctl --user restart "$service" || ! bash "$check_http" "$url"; then
    journalctl --user -u "$service" -n 30 --no-pager >&2 || true
    if [[ -n "$previous" ]]; then
        activate "$previous"
        systemctl --user restart "$service"
    else
        systemctl --user stop "$service"
        rm -- "$demo/current"
    fi
    exit 1
fi

printf 'Demo desplegada: %s\n' "$url"
