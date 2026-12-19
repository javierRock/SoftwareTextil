#!/usr/bin/env bash
set -euo pipefail

reports=build/reports
task_id=$(sed -n 's/^ceTaskId=//p' "$reports/sonar-task.txt")
: "${task_id:?No se encontró el ID de análisis de SonarQube}"
: "${SONAR_TOKEN:?Falta la credencial de SonarQube}"
: "${SONAR_HOST_URL:?Falta la URL de SonarQube}"

sonar_get() {
    # Envía el token por stdin para no exponerlo en los argumentos de curl.
    printf 'header = "Authorization: Bearer %s"\n' "$SONAR_TOKEN" |
        curl --config - --fail --silent --show-error --max-time 10 --get \
            "${SONAR_HOST_URL%/}/api/$1" --data-urlencode "$2"
}

while true; do
    task=$(sonar_get ce/task "id=$task_id")
    status=$(jq -er '.task.status' <<< "$task")
    printf 'Análisis SonarQube: %s\n' "$status"
    case "$status" in
        SUCCESS)
            analysis_id=$(jq -er '.task.analysisId' <<< "$task")
            break
            ;;
        PENDING|IN_PROGRESS) sleep 3 ;;
        *) exit 1 ;;
    esac
done

sonar_get qualitygates/project_status "analysisId=$analysis_id" > "$reports/sonar-gate.json"
gate=$(jq -er '.projectStatus.status' "$reports/sonar-gate.json")
printf 'Quality Gate: %s\n' "$gate"
test "$gate" = OK
