#!/usr/bin/env bash
set -euo pipefail

# Un clúster por entorno, accesible solo por socket y con el usuario de Linux.
action=${1:?Indica start, stop o socket}
state=${2:?Indica el directorio del clúster}
data="$state/data"
socket_file="$state/socket"

if [[ "$action" == socket ]]; then
    cat "$socket_file"
    exit
fi
if [[ "$action" == stop && ! -d "$state" ]]; then
    exit
fi

pg_bin=${PG_BINDIR:-$(pg_config --bindir)}
if [[ ! -x "$pg_bin/pg_ctl" || ! -x "$pg_bin/initdb" ]]; then
    echo 'Instala el servidor PostgreSQL o configura PG_BINDIR.' >&2
    exit 1
fi

case "$action" in
    start)
        umask 077
        mkdir -p "$state"
        if [[ ! -s "$data/PG_VERSION" ]]; then
            "$pg_bin/initdb" -D "$data" --encoding=UTF8 --locale=C \
                --auth-local=peer --auth-host=scram-sha-256
        fi
        if ! "$pg_bin/pg_ctl" -D "$data" status >/dev/null; then
            if [[ ! -s "$socket_file" || ! -d "$(cat "$socket_file")" ]]; then
                mktemp -d /tmp/softwaretextil-pg.XXXXXX > "$socket_file"
            fi
            socket=$(cat "$socket_file")
            "$pg_bin/pg_ctl" -D "$data" -l "$state/postgresql.log" -w -t 30 \
                -o "-p 5432 -c listen_addresses='' -k $socket" start || {
                    tail -n 30 "$state/postgresql.log" >&2
                    exit 1
                }
        fi
        if [[ $# -eq 3 ]]; then
            socket=$(cat "$socket_file")
            if ! "$pg_bin/psql" -X -w -h "$socket" -p 5432 -U "$(id -un)" -d "$3" -c 'SELECT 1' >/dev/null 2>&1; then
                "$pg_bin/createdb" -w -h "$socket" -p 5432 -U "$(id -un)" -- "$3"
            fi
        fi
        ;;
    stop)
        if "$pg_bin/pg_ctl" -D "$data" status >/dev/null 2>&1; then
            "$pg_bin/pg_ctl" -D "$data" -m fast -w -t 30 stop
        fi
        if [[ -s "$socket_file" ]]; then
            socket=$(cat "$socket_file")
            if [[ "$socket" == /tmp/softwaretextil-pg.* && -d "$socket" ]]; then
                rmdir -- "$socket"
            fi
            rm -- "$socket_file"
        fi
        ;;
    *)
        echo "Operación desconocida: $action" >&2
        exit 1
        ;;
esac
