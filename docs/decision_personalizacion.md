# Decisión de estrategia de personalización

## 1. El problema

En mi proyecto, el enrutador de mensajes (`src/enrutamiento.py`) clasifica cada mensaje entrante en pregunta, queja o sugerencia con un paso de texto libre, y el agente (`src/agente_supervision.py`) trabaja con tickets y reembolsos. Quiero que esa clasificación incluya también una prioridad (alta, media o baja) y que el resultado lo lea otro programa, así que debe llegar siempre como un JSON con exactamente dos claves: {"categoria": ..., "prioridad": ...}. El problema no es que el modelo no sepa clasificar, sino que la forma de la salida no es consistente. Es la misma tarea del dataset de `src/dataset_tuning.py`.

## 2. Resultado del método

- RAG: 2 puntos
- Fine-tuning: 1 puntos
- PEFT: 3 puntos

Ganadora: **PEFT**. No hay empate: la segunda es RAG con 2 puntos, uno menos.

## 3. Técnica elegida y por qué

**PEFT.** Ganó por 3 puntos contra 2 de RAG y 1 de Fine-tuning completo, sin empate. Las respuestas que lo explican:

- **Es un problema de formato (+2 PEFT, +1 Fine-tuning).** Medí 20 mensajes nuevos con un prompt que pide responder solo con el JSON: 13 de 20 (65 %) incumplieron el formato, contra un umbral de 3 (15 %). Los casos están en `docs/medicion_formato_json.json`.
- **La información no cambia (RAG no suma 3).** Las categorías y prioridades no se tocan desde el 2026-11-08, es decir, 0 cambios en los últimos 3 meses contra un umbral de 1 al mes. Al modelo no le falta información: le falta un comportamiento estable.
- **El dataset es chico (Fine-tuning completo no suma 2).** Tengo 15 ejemplos y el criterio pide 200. Reentrenar todos los parámetros con 15 ejemplos no se justifica.
- **Presupuesto limitado (+2 RAG, +1 PEFT).** Cuento con 2 intentos de entrenamiento como máximo. Es un supuesto mío, no un dato medido. Si fuera False, PEFT sigue ganando (2 contra 1 de Fine-tuning y 0 de RAG).
- **Una sola versión del modelo**, así que esa pregunta no suma nada.

**El resultado depende de la respuesta de formato.** Si esa respuesta fuera False, ganaría RAG con 2 puntos contra 1 de PEFT, y RAG no resuelve un problema de formato. Por eso vale la pena mirar cómo falla el formato: en los 13 casos el JSON era válido y correcto, pero venía envuelto en un bloque de código (` ```json `). Eso se puede arreglar sin entrenar nada, quitando el bloque de código o pidiendo salida estructurada a la API. Probé esa corrección sobre las 20 salidas guardadas: quitando el bloque de código, **20 de 20 quedan como JSON válido, con las dos claves y con la categoría correcta**. Es decir, con esta medición el método recomienda PEFT, pero el defecto concreto que midió se resuelve sin entrenar. PEFT solo se justificaría si, con una muestra más grande o con mensajes reales, el modelo siguiera fallando en el formato o en el criterio (categoría y prioridad) después de esa corrección. Mi recomendación práctica es aplicar primero la corrección barata y reservar el tuning para ese caso.

Límites de la medición: los 20 mensajes los redacté como mensajes de prueba (no son mensajes reales de clientes), se usó un solo prompt y una sola corrida. La prioridad no se comparó contra una etiqueta, solo que el valor fuera válido.

## 4. Qué necesitarías para ejecutarla

- **Ejemplos:** tengo 15 etiquetados (5 por categoría) y necesito 200, así que **faltan 185**. Con 200 ejemplos y balance parejo, son unos 67 por categoría.
- **Etiquetado:** 185 ejemplos a 5 min cada uno son 15,42 h, es decir $385,42 a $25/h.
- **Revisión:** 20 ejemplos al azar a 2 min cada uno, para buscar contradicciones, son 0,67 h y $16,67. En total son 16,08 h y $402,08, casi 2 jornadas de 8 h.
- **Intentos:** como máximo 2 entrenamientos.
- **Pendiente de verificar:** que mi cuenta tenga tuning habilitado. No lo he comprobado ni he enviado ningún trabajo.
- **Línea base:** repetir la medición de los 20 mensajes (13 de 20 incumplen hoy) después del tuning, y también después de la corrección barata del bloque de código, para saber cuál de las dos mejora el resultado.

Los $25/h y los 5 min por ejemplo son los valores de la lección, no datos míos. Si mi tiempo real de etiquetado es distinto, hay que recalcular con `estimar_costo_de_etiquetar` en `src/decision.py`.
