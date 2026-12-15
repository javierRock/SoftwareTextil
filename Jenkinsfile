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
        string(name: 'SONAR_PROJECT_KEY', defaultValue: 'softwaretextil-jenkins-validation',
            description: 'Proyecto habilitado para la credencial de análisis de Jenkins.')
        string(name: 'SONAR_HOST_URL', defaultValue: 'http://127.0.0.1:9000',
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
                sh '''
                    make clean
                    mkdir -p build/reports
                    git rev-parse HEAD | tee build/reports/git-sha.txt
                '''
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
                          -Dsonar.scm.revision="$(cat build/reports/git-sha.txt)" \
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
                sh 'docker build -t "softwaretextil:${BUILD_NUMBER}" -t softwaretextil:latest .'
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
                        export DB_NAME=software_textil_app DB_USER=postgres DB_PASSWORD="$(openssl rand -hex 24)"
                        export SOFTWARETEXTIL_IMAGE="softwaretextil:${BUILD_NUMBER}"
                        project="${COMPOSE_PROJECT_NAME}-app"
                        docker compose -p "$project" up -d --wait --no-build web >&2
                        endpoint=$(docker compose -p "$project" port web 8000)
                        port=${endpoint##*:}
                        test "$port" -gt 0
                        base_url="http://127.0.0.1:$port"
                        root=$(curl --retry 15 --retry-delay 2 --retry-all-errors --fail --silent --show-error \
                            -o /dev/null -w '%{http_code}' "$base_url/")
                        js=$(curl --fail --silent --show-error \
                            -o /dev/null -w '%{http_code}' "$base_url/static/zuren/assets/app.js")
                        test "$root" = 200 && test "$js" = 200
                        docker compose -p "$project" exec -T web python manage.py sembrar_demo >&2
                        printf 'Imagen: %s\\nURL: %s\\nGET /: %s\\nGET /static/zuren/assets/app.js: %s\\n' \
                            "$SOFTWARETEXTIL_IMAGE" "$base_url" "$root" "$js" > build/reports/docker-deploy.txt
                        printf '%s\\n' "$base_url"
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
                    docker run --rm --network host --user "$(id -u):$(id -g)" \
                        -v "$PWD:/w" justb4/jmeter:5.5 -n \
                        -Jbase_url="$BASE_URL" -Jjmeter.reportgenerator.temp_dir=/tmp/jmeter \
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
                    docker run --name "$zap" --network host -v "$PWD/build/reports/zap:/zap/wrk" \
                        ghcr.io/zaproxy/zaproxy:stable zap-baseline.py \
                        -t "$BASE_URL" -r zap.html -J zap.json -I || result=$?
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
