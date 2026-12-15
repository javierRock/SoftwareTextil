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
        SOFTWARETEXTIL_IMAGE = "softwaretextil:${BUILD_NUMBER}"
    }
    stages {
        stage('Preparar código') {
            steps {
                checkout scm
                sh '''
                    rm -rf build dist frontend/inventario/dist
                    mkdir -p build/reports
                    git rev-parse HEAD > build/reports/git-sha.txt
                '''
            }
        }
        stage('Construcción') {
            steps {
                sh 'uv sync --locked'
                dir('frontend/inventario') {
                    sh 'npm ci --ignore-scripts'
                    sh 'npm run build'
                }
            }
        }
        stage('PostgreSQL de pruebas') {
            steps {
                script {
                    // El puerto asignado por Docker permite probar varios jobs en el mismo agente.
                    env.COMPOSE_PROJECT_NAME = "textil-${env.BUILD_TAG}".toLowerCase().replaceAll('[^a-z0-9_-]', '-')
                    sh 'DB_PORT=0 docker compose -f compose.quality.yml up -d --wait db'
                    env.DB_PORT = sh(
                        script: 'docker compose -f compose.quality.yml port db 5432', returnStdout: true
                    ).trim().split(':').last()
                }
            }
        }
        stage('Pruebas automatizadas') {
            steps {
                sh '''
                    uv run --locked ruff check .
                    uv run --locked ruff format --check --exclude '*.md' .
                '''
                withEnv(['DJANGO_SETTINGS_MODULE=config.settings.build']) {
                    sh '''
                        uv run --locked python manage.py check
                        uv run --locked python manage.py makemigrations --check --dry-run
                        uv run --locked python manage.py spectacular --validate --fail-on-warn --file build/openapi.yaml
                        diff -u docs/api/openapi.yaml build/openapi.yaml
                    '''
                }
                sh '''
                    PGCONNECT_TIMEOUT=5 uv run --locked pytest --cov \\
                        --cov-report=term --cov-report=html --cov-report=xml \\
                        --junitxml=build/reports/junit.xml

                    node --experimental-test-coverage \\
                        --test-coverage-include='frontend/inventario/src/services/api.js' \\
                        --test-reporter=spec --test-reporter-destination=stdout \\
                        --test-reporter=junit --test-reporter-destination=build/reports/node-junit.xml \\
                        --test-reporter=lcov --test-reporter-destination=build/reports/frontend-lcov.info \\
                        --test frontend/inventario/src/services/*.test.js
                    npm --prefix frontend/inventario run lint
                '''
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
                sh '''
                    uv run --locked python manage.py collectstatic --settings=config.settings.build --noinput --clear
                    uv run --locked python -m scripts.package_release
                    uv run --locked python -m scripts.verify_release
                '''
                archiveArtifacts artifacts: 'dist/*.zip,dist/*.zip.sha256', fingerprint: true
            }
        }
        stage('Imagen Docker') {
            steps {
                sh 'docker build --tag "$SOFTWARETEXTIL_IMAGE" --tag softwaretextil:latest .'
            }
        }
        stage('Despliegue Docker') {
            steps {
                sh '''
                    set +x
                    DJANGO_SECRET_KEY=$(uv run --locked python -c 'from secrets import token_hex; print(token_hex(32))')
                    DB_PASSWORD=$(uv run --locked python -c 'from secrets import token_hex; print(token_hex(24))')
                    export DJANGO_SECRET_KEY DB_PASSWORD

                    DJANGO_LOCAL_HTTP=1 DB_PORT=0 WEB_PORT=0 DB_NAME=software_textil_app DB_USER=postgres \\
                        docker compose -p "${COMPOSE_PROJECT_NAME}-app" up -d --wait --no-build web
                '''
                script {
                    def endpoint = sh(
                        script: 'docker compose -p "${COMPOSE_PROJECT_NAME}-app" port web 8000', returnStdout: true
                    ).trim()
                    env.BASE_URL = "http://${endpoint}"
                    timeout(time: 45, unit: 'SECONDS') {
                        waitUntil(quiet: true) {
                            sh(returnStatus: true, script: '''
                                node --input-type=module -e '
                                    const { BASE_URL, SOFTWARETEXTIL_IMAGE } = process.env;
                                    console.log("Imagen:", SOFTWARETEXTIL_IMAGE);
                                    console.log("URL:", BASE_URL);
                                    for (const path of ["/", "/static/zuren/assets/app.js"]) {
                                        const response = await fetch(BASE_URL + path, {
                                            redirect: "manual",
                                            signal: AbortSignal.timeout(5000),
                                        });
                                        console.log(`GET ${path}: ${response.status}`);
                                        if (response.status !== 200) process.exitCode = 1;
                                    }
                                ' > build/reports/docker-deploy.txt
                            ''') == 0
                        }
                    }
                }
                sh 'docker compose -p "${COMPOSE_PROJECT_NAME}-app" exec -T web python manage.py sembrar_demo'
            }
        }
        stage('Pruebas de API (Newman)') {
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
        stage('Pruebas funcionales (Selenium)') {
            steps {
                sh 'uv run --locked pytest -m funcional --junitxml=build/reports/selenium-junit.xml'
            }
        }
        stage('Rendimiento (JMeter)') {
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
        stage('Seguridad (OWASP ZAP)') {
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
                    result=0
                    docker compose -p "${COMPOSE_PROJECT_NAME}-app" down --volumes || result=$?
                    docker compose -f compose.quality.yml down --volumes || result=$?
                    exit "$result"
                fi
            '''
        }
    }
}
