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
Deseable: RF-06, RF-07 (el RF-07 solo si sobra tiempo: no cabe en el presupuesto de horas)
Fuera de alcance: RF-08 (exige personal y canales de atención en tiempo real que este proyecto no tiene)

Comprobado con `python -m src.presupuesto_alcance`: de 50 horas disponibles se reservan 13 (pruebas 6, documentación 4, defensa 3) y quedan 37 para funcionalidades. Los imprescindibles, junto con la API y el contenedor de la sección 3, suman 32,5 horas; con el RF-06 son 35,5 horas de 37. El RF-07 (9 horas) no cabe. Las horas disponibles son un supuesto mío y debo confirmarlas.

## 3. Arquitectura

- Modelo: Gemini (`gemini-3.5-flash-lite`) para generar las respuestas y `gemini-embedding-001` (3 072 dimensiones) para los embeddings, porque ya está integrado en el cliente del Módulo 2 y las respuestas tardan de 1,3 a 1,5 s en `docs/registros_latencia_costo.jsonl`.
- Vector store: Chroma persistente en `vectorstore/`, con id y fuente por fragmento, porque se reconecta sin recalcular embeddings y alcanzó un recall@3 de 0,96 con 23 fragmentos de 7 documentos (Bloques 24 a 27).
- Orquestación: un agente de LangChain con herramientas y memoria por sesión, con aprobación humana antes de cada reembolso (Bloque 23), más un grafo de LangGraph que detiene la activación de un prompt nuevo hasta que una persona la apruebe (Bloque 32).
- Exposición: una API HTTP con FastAPI y un único punto `/consulta` que recibe el mensaje y un `session_id`; todavía no está construida, hoy el flujo se usa desde la terminal.
- Empaquetado: una imagen Docker con el código y `vectorstore/` como volumen, donde la clave `GEMINI_API_KEY` entra como variable de entorno al arrancar y nunca queda dentro de la imagen; tampoco está construida todavía.

![Diagrama de arquitectura](diagrama_arquitectura.png)

El diagrama muestra la frontera del contenedor, lo que viaja en cada flecha (mensaje, fragmentos con su fuente, prompt con contexto citado, decisión del supervisor) y dónde queda la clave: fuera del repositorio y de la imagen, en el archivo `.env`.

## 4. Criterios de aceptación

[PENDIENTE: se completa en el Bloque 34]

## 5. Plan por hitos

[PENDIENTE: se completa en el Bloque 34]
