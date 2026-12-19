#!/usr/bin/env bash
set -euo pipefail

url=${1:?Indica la URL de la aplicación}
deadline=$((SECONDS + 30))

for page in / /static/zuren/assets/app.js /api/docs/; do
    while true; do
        code=$(curl --silent --output /dev/null --write-out '%{http_code}' \
            --noproxy '*' --connect-timeout 2 --max-time 4 "$url$page" || true)
        if [[ "$code" == 200 ]]; then
            printf 'GET %s%s: HTTP %s\n' "$url" "$page" "$code"
            break
        fi
        if (( SECONDS >= deadline )); then
            printf 'GET %s%s: se esperaba HTTP 200, recibido %s\n' \
                "$url" "$page" "${code:-sin respuesta}" >&2
            exit 1
        fi
        sleep 1
    done
done
