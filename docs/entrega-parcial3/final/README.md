# Validación del candidato SoftwareTextil v1.0.0

- [PR #234 a `dev`](https://github.com/javierRock/SoftwareTextil/pull/234) · [README de evaluación](../../../README.md)
- Commit de código: [`f7b910024acf4889efcf3b6a04104b42bfc09b26`](https://github.com/javierRock/SoftwareTextil/commit/f7b910024acf4889efcf3b6a04104b42bfc09b26)
- Jenkins: [build #11](http://localhost:8080/job/sotfwareTextil/11/) · **SUCCESS**, 14/12/2026 a las 21:50:11 (UTC−5), 172,76 s, todas las etapas ejecutadas · [artefactos originales](http://localhost:8080/job/sotfwareTextil/11/artifact/) (requieren acceso local).

Esta rama guarda los reportes después del build para no modificar el SHA
empaquetado. El [resumen de ejecución](ejecucion.json) procede de la API del
build, las salidas archivadas y la consulta por identificador de análisis en
SonarQube. Los reportes públicos omiten secretos, tokens, cuerpos HTTP,
cabeceras y demás datos del agente que no se necesitan para la evaluación.

| Criterio | Evidencia comprobable | Pendiente |
| --- | --- | --- |
| 1. Repositorio | [PR #233 integrado](https://github.com/javierRock/SoftwareTextil/pull/233) · [PR #234 abierto](https://github.com/javierRock/SoftwareTextil/pull/234) · [flujo de ramas](../../../README.md#repositorio) | Aprobación de la promoción a `main` |
| 2. Pipeline | [Traza de sondeo](sondeo.txt) · [traza abreviada de Jenkins](traza-jenkins.txt) · Checkout del SHA publicado | Disparo directo por webhook |
| 3. Construcción | `uv sync --locked`, `npm ci`, Vite y manifiesto del ZIP limpio · [SHA-256](software-textil-1.0.0.zip.sha256) | Publicar los artefactos con la versión estable |
| 4. Análisis estático | [Quality Gate y métricas](ejecucion.json) · [Ruff antes de la corrección](ruff-dev.txt) | Revisión de la deuda histórica |
| 5. Unitarias | [JUnit en Jenkins](http://localhost:8080/job/sotfwareTextil/11/testReport/) · [totales y cobertura](ejecucion.json) | — |
| 6. Funcionales | [JUnit de Selenium](selenium-junit.xml) · login, catálogo, ingreso de stock y alerta | — |
| 7. API | [OpenAPI](../../api/openapi.yaml) · [BDD](../../api/especificaciones-bdd.md) · [resultados de Newman](ejecucion.json) | — |
| 8. Rendimiento | [60 muestras sin datos de petición](jmeter-muestras.csv) · [HTML en Jenkins](http://localhost:8080/job/sotfwareTextil/11/artifact/build/reports/jmeter-html/index.html) | — |
| 9. Seguridad | [Resumen filtrado](ejecucion.json) · [HTML](http://localhost:8080/job/sotfwareTextil/11/artifact/build/reports/zap/zap.html) y [JSON](http://localhost:8080/job/sotfwareTextil/11/artifact/build/reports/zap/zap.json) en Jenkins | Triage del aviso bajo |
| 10. Gestión de cambios | [Project](https://github.com/users/javierRock/projects/2/views/1) · [trazabilidad](../README.md#gestión-de-cambios) · [revisión solicitada](https://github.com/javierRock/SoftwareTextil/pull/234) | Confirmación de lectura de la notificación |
| 11. Entrega | [Imagen y verificación HTTP](ejecucion.json) · [notas de versión](../v1.0.0.md) · [ZIP archivado](http://localhost:8080/job/sotfwareTextil/11/artifact/dist/software-textil-1.0.0.zip) | Aprobación de fusión y publicación |

## Disparadores

El build #10 fue manual (`UserIdCause`), con el SHA `3de13a4`. Después del
push de `f7b9100`, el sondeo de las 21:50 (UTC−5) del 14/12/2026 encontró el
nuevo HEAD en `refs/heads/feature/parcial3-entrega` e inició #11 con causa
`SCMTriggerCause`. El Jenkinsfile registra también `githubPush()`, pero el
repositorio no tiene webhook activo y Jenkins escucha en localhost. El
registro de sondeo demuestra la detección de un cambio publicado.

## Resultados

- **Construcción y distribución:** Python 3.11.15, Node 26.15.0, uv 0.13.15 y
  npm 12.2.3. Jenkins verificó la distribución extraída. El ZIP tiene
  4 047 324 bytes, manifiesto con versión `1.0.0` y estado Git limpio. La
  [suma publicada](software-textil-1.0.0.zip.sha256) coincide byte a byte con
  el artefacto archivado en #11.
- **SonarQube:** `RUN_SONAR=true`, URL `http://127.0.0.1:9000`, clave
  `softwaretextil-jenkins-validation`. Gate **OK**: 85,3 % de cobertura de
  código nuevo (mínimo 80 %), 0,0 % de duplicación nueva (máximo 3 %) y cero
  infracciones nuevas. El hotspot de instalación npm del build #8 dejó de
  aparecer tras usar `npm ci --ignore-scripts` en Docker.
- **Pruebas:** 449 pytest aprobadas, cobertura 85,94 % (mínimo 85 %), 6
  pruebas Node y 4 de Selenium sin fallos ni casos omitidos. Newman ejecutó
  las seis colecciones: 51 peticiones y 153 aserciones aprobadas sobre
  respuestas HTTP, tiempos `< 2000 ms` y reglas de negocio.
- **JMeter:** 20 muestras de login, 20 de prendas y 20 de stock; **0 errores**.
  Promedio 75,05 ms, p90 199 ms, mínimo 9 ms y máximo 256 ms, bajo el umbral
  de 2 000 ms. El JTL y el informe HTML quedaron archivados.
- **ZAP baseline 2.17.1:** ninguna alerta alta o media; un aviso bajo por
  COEP ausente (`90004`) y dos tipos informativos (aplicación web moderna y
  contenido cacheable). CSP está activa en la SPA. COEP queda para revisión
  de compatibilidad de recursos antes de decidir si se añade al despliegue.
- **Docker:** imagen `softwaretextil:11`, Compose temporal en
  `http://127.0.0.1:32783`. Verificaciones HTTP 200 para `/` y
  `/static/zuren/assets/app.js`; Jenkins retiró los contenedores y volúmenes
  de prueba al finalizar.

## Promoción y seguimiento

Los [issues #81](https://github.com/javierRock/SoftwareTextil/issues/81) y
[#82](https://github.com/javierRock/SoftwareTextil/issues/82) conservan la
validación de Sonar y del sondeo. [#87](https://github.com/javierRock/SoftwareTextil/issues/87)
enlaza el candidato, los artefactos y la promoción pendiente. La versión
estable sigue siendo `main` y `dev` la rama predeterminada; al verificar el
candidato, `main` era ancestro de `dev` con 317 commits de diferencia.
