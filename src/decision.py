"""Decisión fundamentada de estrategia de personalización (Bloque 30).

Corre el método de 5 preguntas sobre el problema del bloque 29 (clasificar
mensajes de soporte en un JSON fijo) y genera el esqueleto de
docs/decision_personalizacion.md.

Uso: python -m src.decision
"""

import os

RUTA_DECISION = "docs/decision_personalizacion.md"

# pregunta -> puntos que suma a cada estrategia cuando la respuesta es True
PUNTOS_POR_PREGUNTA = {
    "informacion_cambia_seguido": {"RAG": 3},
    "problema_de_formato_o_tono": {"PEFT": 2, "Fine-tuning": 1},
    "dataset_grande_y_de_calidad": {"Fine-tuning": 2, "PEFT": 1},
    "presupuesto_limitado_o_iterar_rapido": {"RAG": 2, "PEFT": 1},
    "necesita_multiples_variantes": {"PEFT": 2},
}

PROBLEMA = (
    "En mi proyecto, el enrutador de mensajes (src/enrutamiento.py) clasifica "
    "cada mensaje entrante en pregunta, queja o sugerencia con un paso de "
    "texto libre, y el agente (src/agente_supervision.py) trabaja con tickets "
    "y reembolsos. Quiero que esa clasificación incluya también una "
    "prioridad (alta, media o baja) y que el resultado lo lea otro programa, "
    "así que debe llegar siempre como un JSON con exactamente dos claves: "
    '{"categoria": ..., "prioridad": ...}. El problema no es que el modelo '
    "no sepa clasificar, sino que la forma de la salida no es consistente. "
    "Es la misma tarea del dataset de src/dataset_tuning.py."
)

# Cada respuesta es True/False (nunca None) y lleva su evidencia al lado.
respuestas_mi_caso = {
    # Las categorías y prioridades no cambian desde que se definieron en
    # src/enrutamiento.py (2026-11-08): 0 cambios en los últimos 3 meses, y el
    # criterio pide al menos 1 al mes.
    "informacion_cambia_seguido": False,
    # Medido con 20 mensajes nuevos y un prompt de "responde solo con JSON":
    # 13 de 20 (65 %) incumplen el formato (el JSON llega dentro de un bloque
    # ```json). El criterio pide 3 o más (15 %). Ver docs/medicion_formato_json.json.
    # Los 20 mensajes son de prueba, no de clientes reales; quitando el bloque
    # de código, las 20 salidas quedan válidas.
    "problema_de_formato_o_tono": True,
    # Hay 15 ejemplos etiquetados (src/dataset_tuning.py) y el criterio pide
    # al menos 200: se responde False sin revisar contradicciones.
    "dataset_grande_y_de_calidad": False,
    # SUPUESTO a confirmar: es un proyecto de curso sin presupuesto asignado
    # ni cuenta con tuning verificada; se cuenta con 2 intentos de
    # entrenamiento como máximo. Con False el ganador no cambia: PEFT 2,
    # Fine-tuning 1, RAG 0.
    "presupuesto_limitado_o_iterar_rapido": True,
    # Hay una sola versión del modelo: criterio de 2 o más versiones, no se cumple.
    "necesita_multiples_variantes": False,
}


def estimar_costo_de_etiquetar(
    num_ejemplos: int, minutos_por_ejemplo: float, costo_por_hora: float
) -> tuple[float, float]:
    """Devuelve (horas, costo) de etiquetar num_ejemplos a mano."""
    horas = num_ejemplos * minutos_por_ejemplo / 60
    return horas, horas * costo_por_hora


def recomendar_estrategia(respuestas: dict) -> tuple[dict, list[str]]:
    """Suma los puntos y devuelve (puntos, ganadoras); varias ganadoras = empate."""
    faltantes = [p for p in PUNTOS_POR_PREGUNTA if not isinstance(respuestas.get(p), bool)]
    if faltantes:
        raise ValueError(f"Respuestas sin True/False: {faltantes}")
    puntos = {"RAG": 0, "Fine-tuning": 0, "PEFT": 0}
    for pregunta, pesos in PUNTOS_POR_PREGUNTA.items():
        if respuestas[pregunta]:
            for estrategia, valor in pesos.items():
                puntos[estrategia] += valor
    mejor = max(puntos.values())
    # No se usa max() solo para elegir: ocultaría el empate.
    return puntos, [e for e, p in puntos.items() if p == mejor]


def generar_esqueleto_decision(
    problema: str, puntos: dict, ganadoras: list[str], ruta: str = RUTA_DECISION
) -> bool:
    """Crea el .md con las 4 secciones. No sobrescribe un documento ya completado."""
    if os.path.exists(ruta):
        print(f"{ruta} ya existe: no se sobrescribe.")
        return False
    tabla = "\n".join(f"- {e}: {p} puntos" for e, p in puntos.items())
    if len(ganadoras) > 1:
        veredicto = f"**EMPATE** entre {' y '.join(ganadoras)}: el método no decide por sí solo."
    else:
        veredicto = f"Ganadora: **{ganadoras[0]}**. No hay empate."
    texto = f"""# Decisión de estrategia de personalización

## 1. El problema

{problema}

## 2. Resultado del método

{tabla}

{veredicto}

## 3. Técnica elegida y por qué

[COMPLETAR: técnica elegida y motivo, apoyado en las respuestas y en los costos reales]

## 4. Qué necesitarías para ejecutarla

[COMPLETAR: números concretos: ejemplos que tengo, ejemplos que faltan, horas y costo]
"""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(texto)
    return True


if __name__ == "__main__":
    # Mini-ejercicio: 500 ejemplos a 4 min a $20/h, más una segunda revisión
    # del 20 % a 2 min cada uno.
    h1, c1 = estimar_costo_de_etiquetar(500, 4, 20)
    h2, c2 = estimar_costo_de_etiquetar(500 * 20 // 100, 2, 20)
    print(f"Mini-ejercicio: {h1 + h2:.2f} h, ${c1 + c2:.2f}, {(h1 + h2) / 8:.2f} jornadas de 8 h")

    # Costo de lo que falta para mi caso: de 15 a 200 ejemplos, 5 min c/u a $25/h.
    faltan = 200 - 15
    h, c = estimar_costo_de_etiquetar(faltan, 5, 25)
    print(f"Mi caso: faltan {faltan} ejemplos = {h:.2f} h, ${c:.2f}")

    puntos, ganadoras = recomendar_estrategia(respuestas_mi_caso)
    print(f"Puntos: {puntos} | ganadoras: {ganadoras}")
    if generar_esqueleto_decision(PROBLEMA, puntos, ganadoras):
        print(f"Esqueleto creado en {RUTA_DECISION}")
