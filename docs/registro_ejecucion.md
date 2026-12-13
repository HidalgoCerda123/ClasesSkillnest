# Registro de la ejecución completa

La tabla la genera `python -m src.registrar_ejecucion`; no la edites a mano.

<!-- AUTO:INICIO -->
| Hecho | Valor |
| --- | --- |
| Fecha | 2026-12-13 17:45 |
| Commit | 8b192ff |
| Código sin confirmar | no |
| Huella del código | 2ed36eda9a8d1ceb |
| Modelo | gemini-3.5-flash-lite (real) |
| Componentes de respaldo | ninguno |
| Entorno del servicio | desarrollo |
| Pruebas (pytest) | 190 passed |
| Escenarios cumplidos | 15 de 15 |
| Dos corridas iguales | sí |
| Iteraciones de ajuste | 4 |
| Ajustes conservados | 3 |

Firma: 5e4b5802283fc65d
<!-- AUTO:FIN -->

## Qué se observó

La línea de base cumplía 11 de 15 escenarios: la página no consultaba tickets, no calculaba el monto de un reembolso y nombraba dos de las tres herramientas del agente. Después de los ajustes de la [bitácora](bitacora_ajustes.md) se cumplen los 15, con los mismos resultados en dos corridas. Las preguntas con número de ticket, o con precio y días, se responden ahora desde los datos y sin llamar al modelo. La [Matriz de Pruebas](matriz_pruebas.md) cumple 4 de 5 escenarios; el que falla es la aprobación de reembolsos, que la API no expone.

## Qué no se probó

No usé ningún componente de respaldo: el modelo es el real. Los tickets y la documentación son datos de ejemplo, y las pruebas de pytest simulan el modelo. No se probó: la ejecución de un reembolso con aprobación humana desde la API (CA-08 y CA-09), que no está expuesta; la latencia (RNF-01) ni el formato de las 20 clasificaciones (RNF-03) en esta solución; varios usuarios a la vez; Linux o macOS; ni el despliegue por parte de un compañero.

## Siguiente paso

Pedir a un compañero que despliegue la solución siguiendo solo el README y anotar sus hallazgos en [verificacion_cruzada.md](verificacion_cruzada.md).
