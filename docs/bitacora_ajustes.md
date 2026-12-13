# Bitácora de ajustes de extremo a extremo

- Fecha: 2026-12-13
- Ejecución: `python -m src.ejecutar_escenarios --dos-veces` contra la solución levantada con Compose, por el camino del usuario (interfaz → API → cadena).
- Modelo: Gemini real. Los datos de tickets, reembolsos y documentación son de ejemplo.
- Línea de base: 169 pruebas en verde, 11 de 15 escenarios, 24,9 s, mismos resultados en dos corridas.
- Los escenarios y sus expectativas se escribieron antes de la primera corrida y no se cambiaron después.

## Fallas de la línea de base

| Escenario | Evidencia | Clasificación |
| --- | --- | --- |
| E-05 | La página responde «El contexto no alcanza» a la pregunta del CA-03 | componente: la consulta solo busca en la documentación |
| E-06 | Igual con un ticket inexistente | componente |
| E-07 | Responde «Te devuelven el 80 %», sin el monto | componente: no usa la regla de reembolso |
| E-04 | Nombra dos de las tres herramientas del agente | configuración: el fragmento de `generar_reembolso` queda bajo el puesto 10 |

## Iteraciones

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-05, E-06 | componente | Las preguntas con número de ticket se responden con los datos, sin modelo | 11 de 15 | 13 de 15 | conservar |
| 2 | E-07 | componente | Con precio, días y la palabra devolución o reembolso se calcula el monto | 13 de 15 | 14 de 15 | conservar |
| 3 | E-04 | configuración | Recuperar 4 fragmentos en vez de 3 | 14 de 15 | 14 de 15 | descartar |
| 4 | E-04 | configuración | El corpus dice que `generar_reembolso` es la tercera herramienta del agente, y se reindexa | 14 de 15 | 15 de 15 | conservar |

## Notas

- Las iteraciones 1, 2 y 4 tuvieron una prueba parcial que falló antes del cambio. La 3 solo cambiaba un número y no la tuvo; se revirtió.
- Después de la iteración 4, el recall@3 (`python -m src.evaluacion_recuperacion 3`) sigue en 0,96.
- Quien ya tenga `vectorstore/` debe crearlo de nuevo (paso 4 del README) para recibir el cambio de la iteración 4.
