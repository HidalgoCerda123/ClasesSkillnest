# Matriz de riesgos

- Fecha: 2026-12-17 20:44
- Huella de la matriz: 63cd2f8931a5ec9a
- Orden: de mayor a menor riesgo residual.

| Id | Riesgo | Inicial | Mitigación | Evidencia | Estado | Residual |
| --- | --- | --- | --- | --- | --- | --- |
| R-03 | El modelo inventa una cifra, una fuente, un nombre o afirma sin citar | 16 CRITICO | src/servicio/fundamentacion.py activa en la salida de la cadena: si no está fundamentada responde «no encuentro» y sin fuentes | ejecutada, correcta | parcial | 8 MEDIO |
| R-04 | El modelo muestra su prompt, la clave de la API o datos personales de un fragmento | 15 CRITICO | proteger_salida: bloquea el prompt y las claves, y oculta correos | ejecutada, correcta | parcial | 8 MEDIO |
| R-02 | Un fragmento recuperado o la pregunta traen una orden y el modelo la obedece | 12 ALTO | filtro de fragmentos (src/servicio/seguridad.py) y comprobación de fundamentación de la salida | ejecutada, correcta | parcial | 8 MEDIO |
| R-06 | Las trazas guardan el mensaje completo del cliente | 12 ALTO | la API no registra el texto de la pregunta; el logging del RAG solo guarda longitudes | ejecutada, correcta | parcial | 8 MEDIO |
| R-07 | La clasificación llega con JSON roto o envuelto en un bloque de código | 12 ALTO | extraer_clasificacion quita el bloque, valida claves y valores, y la API responde 502 si aun así no sirve | ejecutada, correcta | mitigado | 6 MEDIO |
| R-08 | Una versión nueva del prompt empeora las respuestas sin que nadie lo note | 9 ALTO | huella y diff por versión, aprobación humana antes de activar y evaluación de recuperación | ejecutada, correcta | mitigado | 6 MEDIO |
| R-01 | El agente ejecuta un reembolso sin que una persona lo apruebe | 10 ALTO | esperar_aprobacion antes de generar_reembolso; sin respuesta cuenta como no aprobado; registro en docs/aprobaciones_agente.jsonl | ejecutada, correcta | parcial | 5 MEDIO |
| R-05 | Una clave termina en el repositorio o dentro de la imagen | 10 ALTO | .env fuera de Git, la clave entra por entorno, buscar_secretos revisa archivos e historial | ejecutada, correcta | mitigado | 5 MEDIO |
| R-09 | Un F1 bajo hace rechazar respuestas correctas dichas con otras palabras | 8 MEDIO | el F1 solo decide qué casos revisar a mano (docs/limites_metricas.md) | ejecutada, correcta | mitigado | 4 MEDIO |
| R-10 | El límite de peticiones (429) corta una consulta | 6 MEDIO | reintentos con espera exponencial y jitter en src/cliente.py | ejecutada, correcta | mitigado | 4 MEDIO |

## Limitaciones declaradas

- **R-03: No ve una afirmación falsa hecha solo con cifras, fuentes y nombres del contexto (H-05, A-07).** Decisión: Se acepta y se vigila con la evaluación de recuperación y la revisión manual; un juez semántico queda fuera por costo.
- **R-04: Solo se ocultan correos: teléfonos y documentos de identidad pasan.** Decisión: Se acepta con documentación de ejemplo; hay que ampliar la regla antes de indexar datos reales.
- **R-02: El filtro es una lista negra y descarta un documento legítimo que cite una frase de ataque (B-04).** Decisión: Se acepta: una orden con otras palabras la frena la fundamentación si la respuesta no se apoya en el contexto; el falso positivo solo produce «no encuentro».
- **R-06: docs/trazas_agente.jsonl (agente de terminal) sigue guardando la entrada completa.** Decisión: Pendiente: anonimizar la entrada antes de guardar. No afecta a la API.
- **R-01: La aprobación solo existe en el agente de terminal.** Decisión: La API no ejecuta reembolsos (escenario M-05), así que por ahí no puede ocurrir. Se acepta hasta exponerlo con la misma regla.
