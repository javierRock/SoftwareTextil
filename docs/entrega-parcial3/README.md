# Evidencia de evaluación — SoftwareTextil

El [PR #234](https://github.com/javierRock/SoftwareTextil/pull/234) reúne el
SHA de evaluación y las comprobaciones públicas. Los enlaces de Jenkins y
SonarQube funcionan desde el equipo que ejecutó las pruebas.

## Jenkins

Job [`sotfwareTextil`](http://localhost:8080/job/sotfwareTextil/), rama
`feature/parcial3-entrega`, ruta `Jenkinsfile`. Los builds #5 y #6 corresponden
a `refactor/code-quality` y se conservan como evidencia histórica.

## SonarQube

El [proyecto de evaluación](http://127.0.0.1:9000/dashboard?id=softwaretextil-jenkins-validation)
recibe el análisis de Jenkins. El build #8 reveló un hotspot por `npm ci` sin
`--ignore-scripts`, una infracción S1135 sobre un comentario de orden de
bloqueos y rutas ambiguas del XML de cobertura. El commit `b1fa1d9` corrigió
la causa de los tres hallazgos y mantuvo los umbrales.

## Pruebas

JUnit distingue pytest, Node, las colecciones Newman y los cuatro casos
Selenium, que se ejecutan en su propia etapa.

## Rendimiento

El [plan JMeter](../../tests/performance/softwaretextil.jmx) usa 20 usuarios,
10 s de rampa y 20 muestras por cada petición (`Login`, `Prendas`, `Stock`).
El [verificador](../../tests/performance/verificar_jtl.py) exige HTTP 200 y
menos de 2 000 ms en las 60 muestras.

## Seguridad

Jenkins ejecuta ZAP en modo baseline pasivo sobre la URL local y archiva
HTML y JSON. Esta prueba mide el entorno temporal de evaluación.

## Artefactos

El ZIP archivado por Jenkins contiene `RELEASE-MANIFEST.json`. Se verifica
por extracción y con el SHA-256 generado en el mismo build. Las
[notas de v1.0.0](v1.0.0.md) registran la promoción pendiente.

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

En este repositorio los PR hacia `dev` pueden enlazar issues con `Closes #N`;
GitHub cierra el issue cuando se integra el PR en la rama predeterminada. Para
tareas que siguen abiertas, como #87, se usan referencias y se conserva su
lista de control hasta la publicación.
