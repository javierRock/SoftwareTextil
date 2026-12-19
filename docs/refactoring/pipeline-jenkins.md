# Integración continua de SoftwareTextil en Jenkins

El [Jenkinsfile](../../Jenkinsfile) construye un ZIP, lo prueba en una instancia
temporal y despliega la versión aprobada como demo persistente en el agente.
El [README](../../README.md#cicd) explica las 11 etapas y sus reportes.

## Configuración del job

- En **Configurar → Pipeline** del job `sotfwareTextil`, selecciona
  **Pipeline script from SCM** y **Git**. Usa **Repository URL**
  `git@github.com:javierRock/SoftwareTextil.git`, la credencial SSH de GitHub
  y **Script Path** `Jenkinsfile`.
  En **Branches to build**, usa `*/dev` una vez publicado allí este cambio.
  Si hay un **Refspec** personalizado de la rama anterior, déjalo vacío para
  usar el predeterminado o actualízalo a la nueva rama.
- Si Jenkins muestra `github.com port 22: Connection timed out`, el fallo
  ocurre al descargar el código por SSH, antes de leer el `Jenkinsfile`.
  Para conservar la URL SSH, configura el bloque `Host github.com` en
  `~/.ssh/config` del usuario que ejecuta Jenkins con `HostName ssh.github.com`,
  `Port 443` y `HostKeyAlias github.com`. Conserva su clave SSH existente.
  `HostKeyAlias` usa la clave de servidor de GitHub ya verificada en `known_hosts`.
  Comprueba la conexión con `git ls-remote origin` desde el repositorio.
- Ejecuta el job en un único agente Linux preparado para la demo.
  El staging usa `127.0.0.1:18083`.
- El usuario del agente necesita Git, Bash, Make, `curl`, `jq`, `uv`, Python 3.11+,
  [Node.js](../../.node-version) y npm, PostgreSQL 16+ (servidor y clientes),
  Chromium/Chrome con ChromeDriver, Java y SonarScanner CLI. Si `pg_config`
  no señala al directorio de binarios de PostgreSQL, define `PG_BINDIR`.
- Instala Apache JMeter 5.6.3 y OWASP ZAP con Automation Framework
  (validación local con ZAP 2.17.1). Pon `jmeter` y `zap.sh` en el `PATH` del
  agente, o configura `JMETER_HOME` y `ZAP_BIN`, respectivamente. ZAP usa
  `127.0.0.1:18084` para su proxy local.
- Usa los plugins **Pipeline**, **Git**, **GitHub**, **JUnit**,
  **Timestamper** y **Credentials Binding**. Jenkins ejecuta SonarScanner
  en `http://127.0.0.1:9000` con la credencial *Secret text*
  `sonarqube-softwaretextil`, autorizada para `softwaretextil-jenkins-validation`.
  En la etapa siguiente, el script de Quality Gate consulta la API por el ID
  del análisis de ese build. `RUN_SONAR=false` sirve para diagnóstico: omite
  SonarQube, la demo y la publicación del ZIP.
- Ejecuta el job una vez para registrar los disparadores. Para evidenciar el
  evento de push, configura en GitHub un webhook a
  `https://<jenkins>/github-webhook/` y verifica la causa del nuevo build.
  Si Jenkins solo escucha en localhost, el sondeo SCM sigue disponible.

## Demo persistente

Prepara una vez una base exclusiva en el PostgreSQL del sistema:

```bash
sudo -u postgres createuser --pwprompt softwaretextil_demo
sudo -u postgres createdb -O softwaretextil_demo softwaretextil_demo
```

Desde un checkout, como el usuario Linux que ejecuta el agente:

```bash
install -d -m 700 ~/.local/share/softwaretextil-demo
mkdir -p ~/.config/systemd/user
install -m 644 scripts/ci/softwaretextil-demo.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable softwaretextil-demo.service
```

Si el usuario del agente no inicia sesión, un administrador habilita
`loginctl enable-linger <usuario-del-agente>` para que systemd de usuario
permanezca activo. El agente debe poder ejecutar `systemctl --user`.

Guarda estas variables en `~/.local/share/softwaretextil-demo/.env`,
con permisos `600`. Usa la contraseña anterior y genera una clave estable para
Django (por ejemplo, con `uv run python -c 'import secrets; print(secrets.token_urlsafe(48))'`).

```dotenv
DB_NAME=softwaretextil_demo
DB_USER=softwaretextil_demo
DB_PASSWORD=<contraseña de la base demo>
DB_HOST=127.0.0.1
DB_PORT=5432
DJANGO_SECRET_KEY=<clave generada>
```

Jenkins instala el ZIP, migra la base y siembra los datos solo la primera
vez. Reinicia el servicio y comprueba la app, sus estáticos y Swagger en
`http://127.0.0.1:8084/`. Si falla el arranque, intenta volver al código
anterior; las migraciones aplicadas no se revierten automáticamente.
Para consultar el servicio usa `systemctl --user status softwaretextil-demo`
y `journalctl --user -u softwaretextil-demo -n 50`.

## Evidencia de un build

En **Stages** comprueba el orden y el Quality Gate; en **Tests**, los JUnit;
en **Artifacts**, los reportes, el ZIP y su checksum. `git-sha.txt` identifica
el commit. La [guía de reproducción local](ejecucion-local.md) sirve para la
comparación histórica de SonarQube.


## Ejecución verificada el 23 de noviembre de 2026

Jenkins 2.580.2, build #3, ejecutó el commit `11fa65f` de `refactor/code-quality` desde un espejo Git local verificado con el mismo SHA publicado. Construyó la SPA con Node 22.14.0, validó configuración y migraciones de Django, y archivó la distribución después de verificar el ZIP y su checksum. Publicó **415 pruebas aprobadas y 0 fallidas**, incluidas 410 de Pytest y 5 de Node. Retiró el PostgreSQL aislado de esa ejecución al finalizar.

El scanner importó el XML y el LCOV generados por el job. La clave aislada `softwaretextil-jenkins-validation` tenía `a312d0a` como línea base. El build terminó en **FAILURE** porque SonarQube midió **55,2 %** de cobertura de código nuevo frente al **80 %** exigido. `make check` siguió deteniéndose en 58 diagnósticos de Ruff en una ejecución aparte.

[Consola del build](evidencias/jenkins-2026-11-23/consola.txt) · [Build y artefactos](evidencias/jenkins-2026-11-23/ejecucion.json) · [JUnit en Jenkins](evidencias/jenkins-2026-11-23/pruebas.json) · [Quality Gate de Jenkins](evidencias/jenkins-2026-11-23/quality-gate.json) · [Resultado de make check](evidencias/jenkins-2026-11-23/make-check-resumen.txt).

## Validación posterior en Jenkins

El 23 de noviembre de 2026, el build #5 de `sotfwareTextil` terminó en **SUCCESS**. Ejecutó el commit [`358879b`](https://github.com/javierRock/SoftwareTextil/commit/358879bbbc1d809b31902c60b7db07022a0b4120) de `refactor/code-quality` en Jenkins 2.580.2.

| Etapa | Resultado |
| --- | --- |
| Construcción y distribución | Jenkins construyó el frontend, verificó la distribución ZIP y archivó el paquete con su SHA-256. |
| Pruebas automatizadas | Pasaron 412 pruebas de Python y 6 de Node. Pytest-cov registró 85,27 % de cobertura global de Python. |
| Análisis SonarQube | El scanner importó el XML de Python y el LCOV de JavaScript. SonarQube devolvió `QUALITY GATE STATUS: PASSED` en el proyecto `softwaretextil-jenkins-validation`. |

![Jenkins build 5 con construcción, pruebas, distribución y Quality Gate aprobados](evidencias/capturas-exposicion/jenkins-build-5.png)

El [PR #46](https://github.com/javierRock/SoftwareTextil/pull/46) ya se integró a `dev`. La [comparación antes y después](sonarqube-local.md#capturas-de-la-comparación) corresponde a dos análisis anteriores. Los jobs de backend y frontend también aprobaron en [GitHub Actions para el mismo commit](https://github.com/javierRock/SoftwareTextil/actions/runs/45305647561). La ejecución del parcial se documenta en [el registro de evaluación](../entrega-parcial3/README.md).
