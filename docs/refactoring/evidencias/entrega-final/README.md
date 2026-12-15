# Validación Jenkins de la entrega

Jenkins validó el commit `608ca47ea899e1effa6c33ba64cec28fed89a1c1` en un agente local. El build **#5** comenzó el 14/12/2026 a las 21:41:07 (Lima) cuando el sondeo SCM detectó un cambio en el espejo Git de la rama candidata.

| Comprobación | Resultado observado |
| --- | --- |
| Pipeline | **SUCCESS** |
| Pruebas Python | 447 aprobadas. Incluyen la integración pedido → pago → despacho. |
| Pruebas Node | 6 aprobadas en la suite del cliente HTTP. |
| SonarQube | Quality Gate **OK**. El scanner de SonarQube 9.9.7 avisó que su analizador usó Python 3.10 como referencia. La suite Python se ejecutó con 3.11. |
| OpenAPI y Newman | Contrato comprobado durante la construcción. 6 colecciones, 144 comprobaciones y 0 fallos. |
| Selenium | 4 pruebas aprobadas en navegador. |
| JMeter | 60 respuestas HTTP 200. P95 185 ms y máximo 199 ms. |
| ZAP | Baseline pasivo completado. Alertas altas 0, medias 0, bajas 1 e informativas 2. |
| Docker | La SPA y su JavaScript respondieron HTTP 200 en el contenedor. El pipeline retiró el entorno temporal al terminar. |
| Distribución | ZIP validado con SHA-256 `5d256ef7b980aa7c4ab69c97f1b0ef413087a43e37aebecc6de71c4a82cf6ad2`. |

## Resultado por etapa

| Etapa | Estado |
| --- | --- |
| Checkout | SUCCESS |
| Tool Check | SUCCESS |
| PostgreSQL de pruebas | SUCCESS |
| Construcción | SUCCESS |
| Pruebas automatizadas | SUCCESS |
| SonarQube y Quality Gate | SUCCESS |
| Distribución verificable | SUCCESS |
| Docker Build | SUCCESS |
| Docker Deploy | SUCCESS |
| API Tests (Postman) | SUCCESS |
| Functional Tests (Selenium) | SUCCESS |
| Performance (JMeter) | SUCCESS |
| Security (OWASP ZAP) | SUCCESS |
| Declarative: Post Actions | SUCCESS |

## Cómo mostrar la evidencia

Abre el build local y muestra su causa SCM y el commit. En **Artifacts** se guardan los JUnit, el XML de cobertura, el informe de JMeter, el HTML/JSON de ZAP, la imagen identificada por digest, el estado de Compose y el ZIP. La carpeta local de evidencia contiene una copia de esos resultados. En un nuevo agente, reproduce el job con [la guía de Jenkins](../../pipeline-jenkins.md).

La revisión citada es la del código ejecutado. Los commits que adjuntan esta evidencia pueden tener un SHA posterior.
