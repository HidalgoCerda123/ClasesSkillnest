# Ficha de diseño funcional

## 1. Problema de negocio

El equipo de soporte de una empresa que vende productos recibe a diario mensajes de clientes que son preguntas, quejas o sugerencias, y una persona debe leer cada uno, decidir su tipo y su urgencia, y responder. Hoy esa persona busca el estado de cada ticket por separado, consulta las políticas en documentos sueltos y calcula a mano el monto de cada reembolso, por lo que las quejas urgentes esperan en la misma cola que las preguntas simples y algunos reembolsos se calculan mal. Según una estimación de 40 mensajes por día y 6 minutos por mensaje, el equipo gasta unas 4 horas diarias en este trabajo, y cada reembolso mal calculado o aprobado sin revisión es dinero que no se recupera. Se espera reducir ese tiempo a la mitad (estimación: 2 horas diarias) sin que ningún reembolso se pague sin la aprobación de una persona.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El sistema clasifica cada mensaje entrante como pregunta, queja o sugerencia y le asigna una prioridad alta, media o baja, entregando siempre un JSON con las claves categoria y prioridad.
- RF-02: El sistema informa el estado de un ticket (por ejemplo T-1001) y, si se pide, su historial.
- RF-03: El sistema responde preguntas de políticas usando solo la documentación, cita la fuente de cada afirmación con su número entre corchetes y dice explícitamente cuando la documentación no alcanza.
- RF-04: El sistema calcula el monto de un reembolso según los días desde la compra: 100 % hasta 10 días, 80 % hasta 30 días y nada después.
- RF-05: El sistema ejecuta un reembolso solo después de que una persona lo apruebe; si no hay respuesta en 300 segundos, queda como no aprobado.
- RF-06: El sistema registra cada interacción y su consumo sin guardar el texto completo de los mensajes de los clientes.
- RF-07: El sistema avisa por correo al cliente cuando cambia el estado de su ticket.
- RF-08: El sistema atiende consultas de clientes por chat en vivo o por teléfono.

### Requerimientos no funcionales

- RNF-01: Latencia: el tiempo total de una consulta de documentación (embedding de la pregunta, búsqueda y generación) debe ser de 4 000 ms o menos en al menos el 90 % de las consultas, medido con las 15 preguntas de evaluación de `src/evaluacion_recuperacion.py` (hoy: de 2 004 a 2 560 ms en 4 consultas).
- RNF-02: Calidad de la recuperación: el recall@3 promedio debe ser de 0,90 o más, medido con las 15 preguntas etiquetadas a mano de `src/evaluacion_recuperacion.py` (hoy: 0,96).
- RNF-03: Formato: al menos el 95 % de las clasificaciones deben llegar como JSON válido con las dos claves exactas, medido con los 20 mensajes de prueba de `docs/medicion_formato_json.json` (hoy: 7 de 20, es decir 35 %; con la corrección del bloque de código, 20 de 20).
- RNF-04: Seguridad: 0 reembolsos ejecutados sin una aprobación humana registrada, medido con las pruebas de `tests/test_agente_supervision.py` y el registro `docs/aprobaciones_agente.jsonl`.

### Alcance

Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05
Deseable: RF-06, RF-07 (solo si sobra tiempo: ninguno cabe en el presupuesto de horas)
Fuera de alcance: RF-08 (exige personal y canales de atención en tiempo real que este proyecto no tiene)

Comprobado con `python -m src.presupuesto_alcance`: de 50 horas disponibles se reservan 17 (pruebas 6, documentación 4, defensa 3, imprevistos 4) y quedan 33 para funcionalidades. Los imprescindibles, junto con la API y el contenedor de la sección 3, suman 32,5 horas de 33, así que no cabe ningún deseable: el RF-06 (3 horas) y el RF-07 (9 horas) quedan fuera del plan. Las horas disponibles son un supuesto mío y debo confirmarlas.

## 3. Arquitectura

- Modelo: Gemini (`gemini-3.5-flash-lite`) para generar las respuestas y `gemini-embedding-001` (3 072 dimensiones) para los embeddings, porque ya está integrado en el cliente del Módulo 2 y las respuestas tardan de 1,3 a 1,5 s en `docs/registros_latencia_costo.jsonl`.
- Vector store: Chroma persistente en `vectorstore/`, con id y fuente por fragmento, porque se reconecta sin recalcular embeddings y alcanzó un recall@3 de 0,96 con 23 fragmentos de 7 documentos (Bloques 24 a 27).
- Orquestación: un agente de LangChain con herramientas y memoria por sesión, con aprobación humana antes de cada reembolso (Bloque 23), más un grafo de LangGraph que detiene la activación de un prompt nuevo hasta que una persona la apruebe (Bloque 32).
- Exposición: una API HTTP con FastAPI y un único punto `/consulta` que recibe el mensaje y un `session_id`; todavía no está construida, hoy el flujo se usa desde la terminal.
- Empaquetado: una imagen Docker con el código y `vectorstore/` como volumen, donde la clave `GEMINI_API_KEY` entra como variable de entorno al arrancar y nunca queda dentro de la imagen; tampoco está construida todavía.

![Diagrama de arquitectura](diagrama_arquitectura.png)

El diagrama muestra la frontera del contenedor, lo que viaja en cada flecha (mensaje, fragmentos con su fuente, prompt con contexto citado, decisión del supervisor) y dónde queda la clave: fuera del repositorio y de la imagen, en el archivo `.env`.

## 4. Criterios de aceptación

- CA-01 (RF-01): Ante el mensaje "¿Dónde descargo la factura de mi último pedido?", la salida se convierte a JSON sin error, tiene exactamente las claves categoria y prioridad, y categoria vale "pregunta".
- CA-02 (RF-01): Caso negativo: ante un mensaje vacío, el sistema no entrega ninguna clasificación y responde con un error que pide escribir el mensaje.
- CA-03 (RF-02): Ante "¿En qué estado está el ticket T-1001? Muéstrame el historial", la respuesta dice "en revisión por el equipo técnico" e incluye los tres pasos "creado", "asignado a soporte técnico" y "en revisión".
- CA-04 (RF-02): Caso negativo: ante "¿Cómo va el ticket T-9999?", la respuesta dice que no se encontró ningún ticket con ese número y no menciona ningún estado.
- CA-05 (RF-03): Ante "¿Cuántas veces se reintenta una llamada?", la respuesta indica 3 veces y su cita [n] corresponde a un fragmento de la fuente reintentos.md.
- CA-06 (RF-03): Caso negativo: ante "¿Cuál es la capital de Francia?", que la documentación no cubre, la respuesta dice que el contexto no alcanza y no contiene ninguna cita [n].
- CA-07 (RF-04): Con un precio de 50 000 pesos y 5 días desde la compra el reembolso es de $50000; con 20 días es de $40000; y con 45 días la respuesta dice que ya no corresponde reembolso.
- CA-08 (RF-05): Si la persona responde "s", el reembolso se ejecuta y queda una línea con aprobado=true en `docs/aprobaciones_agente.jsonl`.
- CA-09 (RF-05): Caso negativo: si la persona responde "n" o no responde en 300 segundos, el reembolso no se ejecuta, el resultado dice "no aprobado" y queda una línea con aprobado=false.
- CA-10 (RNF-01): Al medir con `src/registro_rag.py` las 15 preguntas de evaluación enviadas al punto `/consulta`, al menos 14 tienen un tiempo_total_ms de 4 000 o menos.
- CA-11 (RNF-02): Al ejecutar `python -m src.evaluacion_recuperacion 3` dentro del contenedor, el promedio de recall que imprime es de 0.90 o más.
- CA-12 (RNF-03): De los 20 mensajes de prueba de `docs/medicion_formato_json.json`, al menos 19 salidas del sistema se convierten con json.loads sin ningún preprocesamiento y tienen exactamente las claves categoria y prioridad.
- CA-13 (RNF-04): Al ejecutar `pytest tests/test_agente_supervision.py` hay 0 pruebas fallidas, incluida la del reembolso rechazado, que no debe dejar ninguna ejecución del reembolso.

## 5. Plan por hitos

Horas disponibles: 50 h
Margen de imprevistos: 4 h

- H1 (4 h): Clasificación con salida JSON siempre válida: quitar el bloque de código de la salida y validar las dos claves. Cubre: RF-01, RNF-03. Se comprueba con: CA-01, CA-02, CA-12.
- H2 (6 h): Flujo único que consulta tickets, responde con la documentación citada y calcula reembolsos. Cubre: RF-02, RF-03, RF-04. Se comprueba con: CA-03, CA-04, CA-05, CA-06, CA-07.
- H3 (6 h): Reembolso con aprobación humana y registro de cada decisión, listo para recibir la respuesta desde la API. Cubre: RF-05, RNF-04. Se comprueba con: CA-08, CA-09, CA-13.
- H4 (9 h): API HTTP con el punto /consulta que expone los cinco requerimientos imprescindibles. Cubre: RF-01, RF-02, RF-03, RF-04, RF-05, RNF-01. Se comprueba con: CA-10.
- H5 (7,5 h): Contenedor Docker con vectorstore/ como volumen y la clave como variable de entorno, donde la evaluación de la recuperación corre igual que fuera. Cubre: RNF-02. Se comprueba con: CA-11.
- H6 (13 h): Reserva de pruebas, documentación y defensa: verificación final de las métricas y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-03, RNF-04. Se comprueba con: CA-10, CA-11, CA-12, CA-13.

Horas planificadas: 45,5 h, dentro del tope de 46 h (50 h menos 4 h de margen). Las 32,5 h de construcción (H1 a H5) salen de `python -m src.presupuesto_alcance`; las 13 h de H6 son las reservas de pruebas (6), documentación (4) y defensa (3).
