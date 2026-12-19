# Evidencia de evaluación — SoftwareTextil

La validación vigente corresponde al
[build #19 de Jenkins](http://localhost:8080/job/sotfwareTextil/19/):
**SUCCESS**, disparo automático por sondeo SCM, 614 resultados JUnit
aprobados y demo desplegada. La
[captura y los resultados](../../README.md#evidencia-del-build-19) están en
el README principal. Las secciones siguientes conservan los registros de
la entrega anterior y la trazabilidad de los cambios.

El [PR #234](https://github.com/javierRock/SoftwareTextil/pull/234) reúne el
SHA de evaluación y las comprobaciones públicas. Los enlaces de Jenkins y
SonarQube funcionan desde el equipo que ejecutó las pruebas.

El [registro público del candidato v1.0.0](https://github.com/javierRock/SoftwareTextil/tree/docs/parcial3-evidencia/docs/entrega-parcial3/final)
contiene la revisión exacta empaquetada, la causa de la ejecución, sus
reportes resumidos y el checksum. La evidencia posterior se guarda en una
rama documental para conservar el SHA de código que produjo el paquete.

## Jenkins

Job [`sotfwareTextil`](http://localhost:8080/job/sotfwareTextil/), rama
`feature/parcial3-entrega`, ruta `Jenkinsfile`. Los builds #5 y #6 corresponden
a `refactor/code-quality` y se conservan como evidencia histórica.

| Build local | Resultados de preparación |
| --- | --- |
| [#7](http://localhost:8080/job/sotfwareTextil/7/) · manual | Instaló los parámetros y disparadores del Jenkinsfile. Faltaba `SONAR_HOST_URL` en los parámetros que conocía el job al encolarlo. |
| [#8](http://localhost:8080/job/sotfwareTextil/8/) · manual | Falló por dos condiciones del Quality Gate; véase el detalle abajo. |
| [#9](http://localhost:8080/job/sotfwareTextil/9/) · manual | Pasaron Sonar, Docker y Newman; falló el selector del aviso del ingreso en Selenium ([#236](https://github.com/javierRock/SoftwareTextil/issues/236)). |
| [#10](http://localhost:8080/job/sotfwareTextil/10/) · manual | `SUCCESS` el 14/12/2026 a las 21:43 (UTC−5), SHA [`3de13a4`](https://github.com/javierRock/SoftwareTextil/commit/3de13a498ee54bf648fd49cca0d7974f075b1735), todas las etapas y distribución de preparación 0.1.0. |

## SonarQube

El [proyecto de evaluación](http://127.0.0.1:9000/dashboard?id=softwaretextil-jenkins-validation)
recibe el análisis de Jenkins. El build #8 reveló un hotspot por `npm ci` sin
`--ignore-scripts`, una infracción S1135 sobre un comentario de orden de
bloqueos y rutas ambiguas del XML de cobertura. El commit `b1fa1d9` corrigió
la causa de los tres hallazgos y mantuvo los umbrales.

En #10 el Gate aprobó: cobertura de código nuevo **85,3 %** (mínimo 80 %),
duplicación nueva **0,0 %** (máximo 3 %) y **0** infracciones nuevas.
El hotspot dejó de detectarse tras eliminar los scripts de instalación npm
en la construcción de la imagen. La SPA volvió a compilar con `npm ci --ignore-scripts`.

## Pruebas

JUnit distingue pytest, Node, las colecciones Newman y los cuatro casos
Selenium, que se ejecutan en su propia etapa.

En #10 pasaron **449** pruebas pytest (cobertura **85,94 %**), **6** de Node,
**4** de Selenium sin omisiones y **153** aserciones Newman en **51**
peticiones. Selenium verificó login, catálogo, ingreso en el historial y
alerta de stock bajo.

## Rendimiento

El [plan JMeter](../../tests/performance/softwaretextil.jmx) usa 20 usuarios,
10 s de rampa y 20 muestras por cada petición (`Login`, `Prendas`, `Stock`).
El [verificador](../../tests/performance/verificar_jtl.py) exige HTTP 200 y
menos de 2 000 ms en las 60 muestras.

En #10 se registraron 60 muestras, cero errores, media **73,47 ms**,
p90 **195,9 ms** y máximo **228 ms**.

## Seguridad

Jenkins ejecuta ZAP en modo baseline pasivo sobre la URL local y archiva
HTML y JSON. Esta prueba mide el entorno temporal de evaluación.

ZAP 2.17.1 en #10: sin alertas altas ni medias; alerta baja por COEP ausente y
dos tipos informativos (aplicación web moderna y contenido cacheable). COEP
se deja para revisión de compatibilidad de recursos; la aplicación ya sirve
CSP propia para la SPA y documentación. El entorno HTTP de CI usa loopback.

## Artefactos

El ZIP archivado por Jenkins contiene `RELEASE-MANIFEST.json`. Se verifica
por extracción y con el SHA-256 generado en el mismo build. Las
[notas de v1.0.0](v1.0.0.md) registran la promoción pendiente.

En #10 la imagen `softwaretextil:10` respondió HTTP 200 para `/` y para
`/static/zuren/assets/app.js`. Jenkins eliminó los contenedores y volúmenes
de pruebas en la etapa final.

## Gestión de cambios

El [Project público](https://github.com/users/javierRock/projects/2/views/1)
tiene `TO-DO`, `CURRENT ITERATION`, `IN PROGRESS`, `FIX VALIDATION` y `DONE`.
`CURRENT ITERATION` reúne `CURRENT` e `ITERATION` de la rúbrica; los demás
estados tienen equivalencia directa.

| Issue | Tipo / responsable | Cambio y verificación |
| --- | --- | --- |
| [#81](https://github.com/javierRock/SoftwareTextil/issues/81) Integrar SonarQube | Requisito técnico / Angelo | [PR #46](https://github.com/javierRock/SoftwareTextil/pull/46), [corrección del gate](https://github.com/javierRock/SoftwareTextil/commit/b1fa1d9), [PR #234](https://github.com/javierRock/SoftwareTextil/pull/234) |
| [#82](https://github.com/javierRock/SoftwareTextil/issues/82) Disparo Jenkins | Requisito técnico / Angelo | [Jenkinsfile](../../Jenkinsfile) y [PR #234](https://github.com/javierRock/SoftwareTextil/pull/234) |
| [#87](https://github.com/javierRock/SoftwareTextil/issues/87) Promoción y versión | Requisito técnico / Angelo | [PR #234](https://github.com/javierRock/SoftwareTextil/pull/234) → [notas v1.0.0](v1.0.0.md) |
| [#62](https://github.com/javierRock/SoftwareTextil/issues/62) Deuda histórica de lint | Mejora / Javier | Historial de correcciones de la refactorización y [PR #46](https://github.com/javierRock/SoftwareTextil/pull/46) |
| [#236](https://github.com/javierRock/SoftwareTextil/issues/236) Confirmación de ingreso en Selenium | Corrección / Javier | [`3de13a4`](https://github.com/javierRock/SoftwareTextil/commit/3de13a4) y JUnit sin omisiones en #10 |

En este repositorio los PR hacia `dev` pueden enlazar issues con `Closes #N`;
GitHub cierra el issue cuando se integra el PR en la rama predeterminada. Para
tareas que siguen abiertas, como #87, se usan referencias y se conserva su
lista de control hasta la publicación.

El [job local Sonar → Project](http://localhost:8080/job/SoftwareTextil-Sonar-Kanban/)
aplica la sincronización por temporizador (build #6: 113 hallazgos exportados,
sin duplicados por publicar). El build #8 ejecutó una simulación manual con la
configuración local: exportó tres hallazgos y calculó una incorporación en
seco. El historial de cambios se conserva en Project y la sincronización se
ejecuta aparte del pipeline principal. No se publica el inventario bruto de hallazgos.

GitHub registró las solicitudes de revisión del PR a Angelo y Lizzy el
14/12/2026 a las 21:45 (UTC−5); se pueden ver en la conversación del
[PR #234](https://github.com/javierRock/SoftwareTextil/pull/234). La solicitud
es el mecanismo de notificación al equipo; no se ha confirmado la lectura.
