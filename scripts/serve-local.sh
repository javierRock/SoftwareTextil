#!/usr/bin/env bash
set -euo pipefail

action=${1:?Indica start, stop, seed, status o url}
app=$(realpath -m "${2:?Indica el directorio de la aplicación}")
state=$(realpath -m "${3:?Indica el directorio de estado}")
check_http="$(dirname "$(realpath "$0")")/check-http.sh"
pid_file="$state/gunicorn.pid"
url_file="$state/url"

running() {
    [[ -s "$pid_file" ]] || return 1
    local pid
    pid=$(cat "$pid_file")
    [[ "$pid" =~ ^[1-9][0-9]*$ && "$(readlink "/proc/$pid/cwd")" == "$app" ]] &&
        grep -azqF "$pid_file" "/proc/$pid/cmdline"
}

case "$action" in
    start)
        if running; then
            bash "$check_http" "$(cat "$url_file")"
            exit
        fi
        port=${4:?Indica el puerto local}
        mkdir -p "$state"
        cd "$app"
        # Comprueba el puerto antes de arrancar para no validar otra aplicación.
        port=$(.venv/bin/python - "$port" <<'PY'
import socket
import sys

port = int(sys.argv[1])
with socket.socket() as listener:
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listener.bind(("127.0.0.1", port))
    except OSError as error:
        raise SystemExit(f"No se pudo usar el puerto local {port}: {error}") from None
    print(listener.getsockname()[1])
PY
        )
        if [[ ! -s "$state/secret-key" ]]; then
            (umask 077; .venv/bin/python -c \
                'from secrets import token_urlsafe; print(token_urlsafe(48))' > "$state/secret-key")
        fi
        export DJANGO_SETTINGS_MODULE=config.settings.prod DJANGO_LOCAL_HTTP=1
        export ALLOWED_HOSTS=127.0.0.1,localhost CSRF_TRUSTED_ORIGINS=
        export DJANGO_SECRET_KEY
        DJANGO_SECRET_KEY=$(cat "$state/secret-key")
        .venv/bin/python manage.py migrate --noinput
        url="http://127.0.0.1:$port"
        printf '%s\n' "$url" > "$url_file"
        .venv/bin/gunicorn config.wsgi:application --bind "127.0.0.1:$port" \
            --workers 2 --daemon --pid "$pid_file" --error-logfile "$state/gunicorn.log"
        if ! bash "$check_http" "$url" || ! running; then
            tail -n 30 "$state/gunicorn.log" >&2
            bash "$0" stop "$app" "$state"
            exit 1
        fi
        ;;
    stop)
        if running; then
            kill -TERM "$(cat "$pid_file")"
            for (( attempt=0; attempt<30; attempt++ )); do
                running || break
                sleep 1
            done
            if running; then
                echo 'Gunicorn no se detuvo en 30 segundos.' >&2
                exit 1
            fi
        fi
        rm -f -- "$pid_file" "$url_file"
        ;;
    seed)
        cd "$app"
        DJANGO_SETTINGS_MODULE=config.settings.dev .venv/bin/python manage.py sembrar_demo
        ;;
    status)
        if running; then
            printf 'Gunicorn activo en %s\n' "$(cat "$url_file")"
        else
            printf 'Gunicorn detenido.\n'
        fi
        ;;
    url)
        url=$(cat "$url_file")
        printf 'SPA:     %s/\nSwagger: %s/api/docs/\n' "$url" "$url"
        ;;
    *)
        echo "Operación desconocida: $action" >&2
        exit 1
        ;;
esac
