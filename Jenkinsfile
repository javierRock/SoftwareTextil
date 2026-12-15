pipeline {
    agent any
    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 45, unit: 'MINUTES')
    }
    triggers {
        githubPush()
        pollSCM('H/5 * * * *')
    }
    parameters {
        booleanParam(name: 'RUN_SONAR', defaultValue: true,
            description: 'Ejecutar el análisis y esperar el Quality Gate. Desactivar solo para validar la configuración de Jenkins.')
        string(name: 'SONAR_PROJECT_KEY', defaultValue: 'softwaretextil-dev-ci',
            description: 'Clave de CI para dev. Usar una clave separada para una comparación.')
        string(name: 'SONAR_HOST_URL', defaultValue: 'http://127.0.0.1:9007',
            description: 'URL accesible desde el agente Jenkins.')
    }
    environment {
        DB_NAME = 'software_textil_quality_jenkins'
        DB_HOST = '127.0.0.1'
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'make clean'
            }
        }
        stage('Tool Check') {
            steps {
                sh '''
                    make prerequisites
                    docker compose version
                    command -v curl
                    command -v openssl
                '''
                script {
                    if (params.RUN_SONAR) {
                        sh 'command -v sonar-scanner'
                    }
                }
            }
        }
        stage('PostgreSQL de pruebas') {
            steps {
                script {
                    // El puerto asignado por Docker permite probar varios jobs en el mismo agente.
                    env.COMPOSE_PROJECT_NAME = sh(returnStdout: true, script: '''
                        printf 'textil-%s' "$BUILD_TAG" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9_-' '-'
                    ''').trim()
                    env.DB_PORT = sh(returnStdout: true, script: '''
                        set -eu
                        export DB_PORT=0
                        docker compose -f compose.quality.yml up -d --wait db >&2
                        endpoint=$(docker compose -f compose.quality.yml port db 5432)
                        port=${endpoint##*:}
                        test "$port" -gt 0
                        printf '%s\n' "$port"
                    ''').trim()
                }
            }
        }
        stage('Construcción') {
            steps {
                sh 'make deps frontend-build'
            }
        }
        stage('Pruebas automatizadas') {
            steps {
                sh 'make lint django-check reportes frontend-reportes'
                sh 'npm --prefix frontend/inventario run lint'
            }
        }
        stage('SonarQube y Quality Gate') {
            when { expression { params.RUN_SONAR } }
            environment {
                SONAR_HOST_URL = "${params.SONAR_HOST_URL}"
                SONAR_PROJECT_KEY = "${params.SONAR_PROJECT_KEY}"
            }
            steps {
                withCredentials([string(credentialsId: 'sonarqube-softwaretextil', variable: 'SONAR_TOKEN')]) {
                    sh '''
                        set +x
                        set -eu
                        test -s build/reports/coverage.xml
                        test -s build/reports/frontend-lcov.info
                        result=0
                        sonar-scanner \
                          -Dsonar.host.url="$SONAR_HOST_URL" \
                          -Dsonar.projectKey="$SONAR_PROJECT_KEY" \
                          -Dsonar.projectName="$SONAR_PROJECT_KEY" \
                          -Dsonar.python.coverage.reportPaths=build/reports/coverage.xml \
                          -Dsonar.scanner.metadataFilePath="$PWD/build/reports/sonar-task.txt" \
                          -Dsonar.qualitygate.wait=true \
                          -Dsonar.qualitygate.timeout=300 \
                          > build/reports/sonar-scanner.log 2>&1 || result=$?
                        cat build/reports/sonar-scanner.log
                        exit "$result"
                    '''
                }
            }
        }
        stage('Distribución verificable') {
            steps {
                sh 'make collect-static release-zip release-verify'
                archiveArtifacts artifacts: 'dist/*.zip,dist/*.zip.sha256', fingerprint: true
            }
        }
        stage('Docker Build') {
            steps {
                script {
                    env.SOFTWARETEXTIL_IMAGE = "softwaretextil:${env.COMPOSE_PROJECT_NAME}"
                }
                sh '''
                    revision=$(git rev-parse HEAD)
                    docker build --label "org.opencontainers.image.revision=$revision" \
                        -t "$SOFTWARETEXTIL_IMAGE" .
                '''
            }
        }
        stage('Docker Deploy') {
            steps {
                script {
                    env.BASE_URL = sh(returnStdout: true, script: '''
                        set +x
                        set -eu
                        export DJANGO_SECRET_KEY="$(openssl rand -hex 32)"
                        export DJANGO_LOCAL_HTTP=1 DB_PORT=0 WEB_PORT=0
                        export ALLOWED_HOSTS=localhost,127.0.0.1,web
                        export DB_NAME=software_textil_app DB_USER=postgres DB_PASSWORD="$(openssl rand -hex 24)"
                        project="${COMPOSE_PROJECT_NAME}-app"
                        docker compose -p "$project" up -d --wait --no-build web >&2
                        endpoint=$(docker compose -p "$project" port web 8000)
                        url="http://$endpoint"
                        mkdir -p build/reports
                        docker compose -p "$project" ps --format json > build/reports/docker-services.json
                        docker image inspect --format '{{.Id}} {{index .Config.Labels "org.opencontainers.image.revision"}}' \
                            "$SOFTWARETEXTIL_IMAGE" > build/reports/docker-image.txt
                        curl --retry 15 --retry-delay 2 --retry-all-errors --fail --silent --show-error \
                            "$url/" -o /dev/null -w 'SPA %{http_code}\n' > build/reports/docker-smoke.txt
                        curl --fail --silent --show-error "$url/static/zuren/assets/app.js" \
                            -o /dev/null -w 'Estáticos %{http_code}\n' >> build/reports/docker-smoke.txt
                        docker compose -p "$project" exec -T web python manage.py sembrar_demo >&2
                        printf '%s\n' "$url"
                    ''').trim()
                }
            }
        }
        stage('API Tests (Postman)') {
            steps {
                sh '''
                    set -eu
                    result=0
                    for module in usuarios catalogo inventario pedidos pagos despachos; do
                        npx --yes newman@6.2.2 run "tests/api/postman/$module.postman_collection.json" \
                            -e tests/api/postman/jenkins.postman_environment.json \
                            --env-var "base_url=$BASE_URL" -r cli,junit \
                            --reporter-junit-export "build/reports/newman-$module-junit.xml" || result=1
                    done
                    exit "$result"
                '''
            }
        }
        stage('Functional Tests (Selenium)') {
            steps {
                sh 'uv run --locked pytest -m funcional --junitxml=build/reports/selenium-junit.xml'
            }
        }
        stage('Performance (JMeter)') {
            steps {
                sh '''
                    docker run --rm --platform linux/amd64 \
                        --network "${COMPOSE_PROJECT_NAME}-app_default" --user "$(id -u):$(id -g)" \
                        -e JVM_XMN=128 -e JVM_XMS=256 -e JVM_XMX=768 \
                        -v "$PWD:/w" justb4/jmeter:5.5 -n \
                        -Jbase_url=http://web:8000 -Jjmeter.reportgenerator.temp_dir=/tmp/jmeter \
                        -j /w/build/reports/jmeter.log -t /w/tests/performance/softwaretextil.jmx \
                        -l /w/build/reports/jmeter.jtl -e -o /w/build/reports/jmeter-html
                    test -s build/reports/jmeter-html/index.html
                    uv run --locked python tests/performance/verificar_jtl.py build/reports/jmeter.jtl
                '''
            }
        }
        stage('Security (OWASP ZAP)') {
            steps {
                sh '''
                    set -eu
                    zap="${COMPOSE_PROJECT_NAME}-zap"
                    # Baseline pasivo sobre el despliegue local del job.
                    # El usuario zap del contenedor necesita escribir en este directorio temporal.
                    install -d -m 0777 build/reports/zap
                    result=0
                    docker run --name "$zap" --network "${COMPOSE_PROJECT_NAME}-app_default" -v "$PWD/build/reports/zap:/zap/wrk" \
                        ghcr.io/zaproxy/zaproxy:stable zap-baseline.py \
                        -t http://web:8000 -r zap.html -J zap.json -I || result=$?
                    test -s build/reports/zap/zap.html
                    test -s build/reports/zap/zap.json
                    exit "$result"
                '''
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'build/reports/**', allowEmptyArchive: true
            junit testResults: 'build/reports/*junit.xml', allowEmptyResults: true
        }
        cleanup {
            sh '''
                if [ -n "${COMPOSE_PROJECT_NAME:-}" ]; then
                    docker rm -fv "${COMPOSE_PROJECT_NAME}-zap" >/dev/null 2>&1 || true
                    docker compose -p "${COMPOSE_PROJECT_NAME}-app" down --volumes
                    docker compose -f compose.quality.yml down --volumes
                fi
            '''
        }
    }
}
