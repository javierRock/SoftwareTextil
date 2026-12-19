pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 45, unit: 'MINUTES')
    }
    triggers {
        githubPush()
        pollSCM('H/5 * * * *')
    }
    parameters {
        booleanParam(name: 'RUN_SONAR', defaultValue: true,
            description: 'Desactiva SonarQube solo para diagnóstico; no despliega ni publica el ZIP.')
        string(name: 'SONAR_PROJECT_KEY', defaultValue: 'softwaretextil-jenkins-validation',
            description: 'Clave autorizada para la credencial de análisis.')
    }
    environment {
        STAGING_PORT = '18083'
        BASE_URL = "http://127.0.0.1:${STAGING_PORT}"
        SONAR_HOST_URL = 'http://127.0.0.1:9000'
        PATH = "${env.PATH}:${env.HOME}/.local/bin"
    }

    stages {
        stage('Construcción (uv y Vite)') {
            steps {
                sh(label: 'Construir y verificar el ZIP', script: '''
                    bash scripts/serve-local.sh stop build/ci/staging build/ci
                    bash scripts/postgres-local.sh stop build/ci/postgres
                    make clean prerequisites
                    mkdir -p build/reports
                    git rev-parse HEAD > build/reports/git-sha.txt
                    make python-deps frontend-build collect-static release-zip
                    uv run --locked python -m scripts.verify_release --destination build/ci/staging
                ''')
            }
        }
        stage('Pruebas unitarias y cobertura') {
            steps {
                sh(label: 'PostgreSQL, pytest, Node y OpenAPI', script: '''
                    JENKINS_NODE_COOKIE=softwaretextil-staging \\
                        bash scripts/postgres-local.sh start build/ci/postgres software_textil_ci
                    export DB_NAME=software_textil_ci DB_USER="$(id -un)" DB_PASSWORD= DB_PORT=5432
                    export DB_HOST="$(bash scripts/postgres-local.sh socket build/ci/postgres)"
                    make django-check lint reportes frontend-reportes
                    npm --prefix frontend/inventario run lint
                ''')
            }
        }
        stage('Análisis SonarQube') {
            when { expression { params.RUN_SONAR } }
            steps {
                withCredentials([string(credentialsId: 'sonarqube-softwaretextil', variable: 'SONAR_TOKEN')]) {
                    sh(label: 'Enviar el análisis y la cobertura', script: '''
                        #!/bin/bash
                        set +x
                        set -euo pipefail
                        test -s build/reports/coverage.xml
                        test -s build/reports/frontend-lcov.info
                        rm -f .scannerwork/report-task.txt
                        sonar-scanner \\
                            -Dsonar.host.url="$SONAR_HOST_URL" \\
                            -Dsonar.projectKey="$SONAR_PROJECT_KEY" \\
                            -Dsonar.projectName="$SONAR_PROJECT_KEY" \\
                            -Dsonar.scm.revision="$(cat build/reports/git-sha.txt)" \\
                            -Dsonar.python.coverage.reportPaths=build/reports/coverage.xml \\
                            |& tee build/reports/sonar-scanner.log
                        cp .scannerwork/report-task.txt build/reports/sonar-task.txt
                    '''.stripIndent().trim())
                }
            }
        }
        stage('Quality Gate') {
            when { expression { params.RUN_SONAR } }
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    withCredentials([string(credentialsId: 'sonarqube-softwaretextil', variable: 'SONAR_TOKEN')]) {
                        sh 'bash scripts/ci/quality-gate.sh'
                    }
                }
            }
        }
        stage('Entorno temporal de pruebas') {
            steps {
                sh(label: 'Arrancar el ZIP con datos de prueba', script: '''
                    bash scripts/postgres-local.sh start build/ci/postgres software_textil_staging
                    export DB_NAME=software_textil_staging DB_USER="$(id -un)" DB_PASSWORD= DB_PORT=5432
                    export DB_HOST="$(bash scripts/postgres-local.sh socket build/ci/postgres)"
                    JENKINS_NODE_COOKIE=softwaretextil-staging \\
                        bash scripts/serve-local.sh start build/ci/staging build/ci "$STAGING_PORT"
                    bash scripts/serve-local.sh seed build/ci/staging build/ci
                ''')
            }
        }
        stage('Rendimiento (JMeter)') {
            steps {
                timeout(time: 10, unit: 'MINUTES') {
                    sh(label: 'Ejecutar y verificar las 60 muestras', script: '''
                        jmeter_bin="${JMETER_HOME:+$JMETER_HOME/bin/}jmeter"
                        command -v "$jmeter_bin" >/dev/null || {
                            echo 'Instala JMeter en el agente o configura JMETER_HOME.' >&2
                            exit 1
                        }
                        "$jmeter_bin" -n -t tests/performance/softwaretextil.jmx \\
                            -Jbase_url="$BASE_URL" \\
                            -Jjmeter.reportgenerator.temp_dir="$WORKSPACE/build/ci/jmeter-temp" \\
                            -j build/reports/jmeter.log -l build/reports/jmeter.jtl \\
                            -e -o build/reports/jmeter-html
                        test -s build/reports/jmeter-html/index.html
                        uv run --locked python tests/performance/verificar_jtl.py build/reports/jmeter.jtl
                    ''')
                }
            }
        }
        stage('Pruebas funcionales (Selenium)') {
            steps {
                sh 'uv run --locked pytest -m funcional --junitxml=build/reports/selenium-junit.xml'
            }
        }
        stage('Pruebas de API (Postman/Newman)') {
            steps {
                sh(label: 'Ejecutar las seis colecciones de Postman', script: '''
                    result=0
                    for module in usuarios catalogo inventario pedidos pagos despachos; do
                        npx --yes newman@6.2.2 run "tests/api/postman/$module.postman_collection.json" \\
                            -e tests/api/postman/jenkins.postman_environment.json \\
                            --env-var "base_url=$BASE_URL" -r cli,junit \\
                            --reporter-junit-export "build/reports/newman-$module-junit.xml" || result=1
                    done
                    exit "$result"
                ''')
            }
        }
        stage('Seguridad (OWASP ZAP)') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    sh(label: 'Revisar pasivamente la instancia temporal', script: '''
                        zap_bin="${ZAP_BIN:-zap.sh}"
                        command -v "$zap_bin" >/dev/null || {
                            echo 'Instala ZAP en el agente o configura ZAP_BIN.' >&2
                            exit 1
                        }
                        export ZAP_REPORT_DIR="$WORKSPACE/build/reports/zap"
                        mkdir -p "$ZAP_REPORT_DIR" build/ci/zap-home
                        "$zap_bin" -cmd -host 127.0.0.1 -port 18084 -dir "$WORKSPACE/build/ci/zap-home" \\
                            -autorun "$WORKSPACE/tests/security/zap.yaml"
                        test -s "$ZAP_REPORT_DIR/zap.html"
                        test -s "$ZAP_REPORT_DIR/zap.json"
                    ''')
                }
            }
        }
        stage('Desplegar demo') {
            when { expression { params.RUN_SONAR } }
            steps {
                sh(label: 'Instalar el ZIP en el servicio local', script: '''
                    #!/bin/bash
                    set -euo pipefail
                    bash scripts/ci/deploy-demo.sh |& tee build/reports/demo-deploy.txt
                '''.stripIndent().trim())
            }
        }
        stage('Publicar entrega en Jenkins') {
            when { expression { params.RUN_SONAR } }
            steps {
                archiveArtifacts artifacts: 'dist/*.zip,dist/*.zip.sha256', fingerprint: true
            }
        }
    }

    post {
        always {
            sh(label: 'Recoger los logs del entorno temporal', script: '''
                if [ -f build/ci/gunicorn.log ]; then
                    cp build/ci/gunicorn.log build/reports/staging-gunicorn.log
                fi
                if [ -f build/ci/postgres/postgresql.log ]; then
                    cp build/ci/postgres/postgresql.log build/reports/postgresql.log
                fi
            ''')
            archiveArtifacts artifacts: 'build/reports/**', allowEmptyArchive: true
            junit testResults: 'build/reports/*junit.xml', allowEmptyResults: true
        }
        cleanup {
            sh(label: 'Detener solo los procesos de esta ejecución', script: '''
                result=0
                if [ -d build/ci ]; then
                    bash scripts/serve-local.sh stop build/ci/staging build/ci || result=1
                    bash scripts/postgres-local.sh stop build/ci/postgres || result=1
                    if [ "$result" -eq 0 ]; then
                        rm -rf build/ci
                    fi
                fi
                exit "$result"
            ''')
        }
    }
}
