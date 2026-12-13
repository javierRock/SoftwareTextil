#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 || ! $1 =~ ^[1-9][0-9]*$ || -z ${2//[[:space:]]/} ]]; then
    printf '%s\n' 'Uso: bash scripts/commit-trabajo-final.sh N "tipo: descripción"' >&2
    exit 2
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

rama=$(git branch --show-current)
if [[ "$rama" != feature/* ]]; then
    printf 'Haz el commit desde una rama feature/*. Rama actual: %s\n' "$rama" >&2
    exit 1
fi

if [[ -z "$(git config --get user.name)" || -z "$(git config --get user.email)" ]]; then
    printf 'Configura user.name y user.email en Git antes de continuar.\n' >&2
    exit 1
fi

if git diff --cached --quiet; then
    printf 'No hay cambios preparados. Revisa git diff y usa git add con tus archivos.\n' >&2
    exit 1
fi

git diff --cached --check
printf 'Autor: %s\n' "$(git var GIT_AUTHOR_IDENT)"
git diff --cached --stat
git commit -m "$2" -m "Fix #$1"
