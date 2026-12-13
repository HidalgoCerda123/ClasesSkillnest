# Matriz de Pruebas

- Fecha: 2026-12-13 17:39
- Huella de la matriz: 4d422d79a38e447c
- Resultado: 4 de 5 escenarios cumplen

| Id | Tipo | Cubre | Escenario | Esperado | Ocurrido | Resultado |
| --- | --- | --- | --- | --- | --- | --- |
| M-01 | válido | RF-01 | Un cliente se queja de un producto roto y se clasifica su mensaje | {"estado": 200, "contiene": ["\"queja\"", "\"prioridad\""]} | 200 {"categoria":"queja","prioridad":"alta"} | CUMPLE |
| M-02 | borde | RF-02 | Pide el historial de su ticket sin usar la palabra «historial» | {"estado": 200, "contiene": ["creado", "en revisión", "escalado"]} | 200 {"respuesta":"El ticket T-1003 está escalado a un especialista. Historial: creado, en revisión, escalado.","fuentes":[]} | CUMPLE |
| M-03 | borde | RF-03 | Pregunta de soporte parecida a la documentación que ella no cubre | {"estado": 200, "sin_informacion": true, "fuentes": []} | 200 {"respuesta":"El contexto no alcanza para responder cuánto tarda el reembolso en llegar a la cuenta.","fuentes":[]} | CUMPLE |
| M-04 | inválido | RF-04 | Calcular un reembolso con días y medio | {"estado": 422, "contiene": ["entrada_invalida", "número entero"]} | 422 {"codigo":"entrada_invalida","mensaje":"dias_desde_compra: debe ser un número entero."} | CUMPLE |
| M-05 | válido | RF-05 | Una persona rechaza un reembolso pedido por el servicio | {"estado": 200, "contiene": ["no aprobado"]} | estado 404, se esperaba 200; no dice «no aprobado». Respuesta: 404 {"codigo":"no_encontrado","mensaje":"La ruta no existe."} | FALLA |

## Hallazgos

Causa posible: defecto, expectativa, limitación o entorno.

### M-05

- Causa: limitación
- Explicación: RF-05 exige aprobación humana antes de ejecutar un reembolso, pero la API no expone ninguna operación para ejecutarlo (hito H3 de la ficha). La ruta y el cuerpo del escenario son una propuesta: la ficha no define ese contrato. La regla de CA-08 y CA-09 sí está probada a nivel de código en `tests/test_agente_supervision.py`.
- Decisión: se acepta en esta entrega; queda pendiente exponer la aprobación en la API.

## Correcciones

- M-02 (2026-12-13): falló en la primera ejecución (3 de 5). Causa: defecto; solo se entregaba el historial si la pregunta decía «historial» o «pasos». Se corrigió en `src/servicio/logica.py`, sin cambiar lo esperado, con una prueba parcial que falló antes del cambio. Sigue siendo una lista de expresiones: otra forma de pedirlo podría no reconocerse.
