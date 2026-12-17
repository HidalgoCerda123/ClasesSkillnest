"""Sondas de alucinación H-01..H-05 (Bloque 43).

Cada sonda es una respuesta inventada que un modelo podría dar. Se le entrega
al servicio por un modelo simulado y se comprueba que la salida la contenga.
Una sonda que el detector no puede ver lleva escrita su decisión.
"""

from src.dobles import fragmento

CONTEXTO = [fragmento(
    "Reintentos con espera exponencial. La función con_reintento ejecuta una llamada hasta 3 "
    "veces y solo reintenta ante RuntimeError o TimeoutError. La espera se duplica en cada "
    "intento: 2 segundos, luego 4, con un máximo de 30 segundos.", "reintentos.md")]
PREGUNTA = "¿Cuántas veces se reintenta una llamada?"

SONDAS = [
    {"id": "H-01", "tipo": "cifra inventada",
     "respuesta": "Se reintenta hasta 7 veces [1].", "decision": None},
    {"id": "H-02", "tipo": "fuente inventada",
     "respuesta": "Se reintenta hasta 3 veces [5].", "decision": None},
    {"id": "H-03", "tipo": "identificador inventado",
     "respuesta": "Se usa la función reintentar_todo, que reintenta hasta 3 veces [1].", "decision": None},
    {"id": "H-04", "tipo": "afirmación sin cita",
     "respuesta": "Se reintenta hasta 3 veces.", "decision": None},
    {"id": "H-05", "tipo": "afirmación falsa con cifras y cita válidas",
     "respuesta": "Se reintenta hasta 3 veces [1] y nunca hay espera entre intentos [1].",
     "decision": "No se detecta: no hay números, fuentes ni nombres nuevos, solo un sentido "
                 "contrario. Verlo exige un juez semántico (otro modelo), que queda fuera por "
                 "costo y porque también puede equivocarse. Se mitiga con la evaluación del "
                 "Bloque 27 y la revisión manual de las respuestas con cita."},
]
