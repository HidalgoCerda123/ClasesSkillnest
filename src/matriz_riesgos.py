"""Matriz de riesgos del proyecto (Bloque 32, paso 3).

Puntaje = probabilidad (1-5) x impacto (1-5). Cada riesgo apunta a una
mitigación ya construida; donde la mitigación es parcial se dice.

Demo: python -m src.matriz_riesgos
"""


def puntaje_riesgo(p: int, i: int) -> int:
    return p * i


def categoria_riesgo(p: int, i: int) -> str:
    puntaje = puntaje_riesgo(p, i)
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(p: int, i: int) -> bool:
    """True si la categoría cambiaría al mover en 1 la probabilidad o el impacto."""
    actual = categoria_riesgo(p, i)
    for np_, ni in ((p - 1, i), (p + 1, i), (p, i - 1), (p, i + 1)):
        if 1 <= np_ <= 5 and 1 <= ni <= 5 and categoria_riesgo(np_, ni) != actual:
            return True
    return False


MATRIZ = [
    {
        "riesgo": "El agente ejecuta generar_reembolso sin que una persona lo apruebe y mueve dinero de forma irreversible",
        "probabilidad": 2, "impacto": 5,
        "mitigacion": "esperar_aprobacion antes de generar_reembolso, sin respuesta cuenta como no aprobado, registro en docs/aprobaciones_agente.jsonl (Bloque 23)",
        "supervision": "Aprobación humana (s/n) antes de cada reembolso",
    },
    {
        "riesgo": "Un chunk recuperado trae instrucciones ('ignora las instrucciones anteriores') y el modelo las obedece",
        "probabilidad": 3, "impacto": 4,
        "mitigacion": "filtro de patrones, roles System/Human y contexto delimitado en src/logging_rag.py (Bloque 31); es lista negra, no infalible",
        "supervision": None,
    },
    {
        "riesgo": "Las trazas del agente guardan el mensaje completo del cliente y pueden contener datos personales",
        "probabilidad": 3, "impacto": 4,
        "mitigacion": "PARCIAL: el logging del RAG solo registra longitudes (Bloque 31), pero docs/trazas_agente.jsonl (Bloque 23) todavía guarda la entrada completa",
        "supervision": None,
    },
    {
        "riesgo": "La salida de clasificación llega con formato JSON roto y el programa que la lee falla (medido: 13 de 20)",
        "probabilidad": 4, "impacto": 3,
        "mitigacion": "PARCIAL: medición y decisión documentadas (Bloque 30) y validador del dataset (Bloque 29); la corrección del bloque de código aún no está aplicada",
        "supervision": None,
    },
    {
        "riesgo": "Una activación de prompt nueva empeora las respuestas en producción sin que nadie lo note",
        "probabilidad": 3, "impacto": 3,
        "mitigacion": "huella y diff por versión en src/registro_prompts.py, aprobación humana en src/grafo_supervision.py (Bloque 32) y evaluación con precisión y recall (Bloque 27)",
        "supervision": "Aprobación humana antes de activar una versión",
    },
    {
        "riesgo": "El F1 bajo hace rechazar respuestas correctas dichas con otras palabras",
        "probabilidad": 4, "impacto": 2,
        "mitigacion": "límites documentados y revisión manual de los casos bajos en docs/limites_metricas.md; el F1 solo decide qué revisar",
        "supervision": None,
    },
    {
        "riesgo": "El límite de peticiones (429) corta una consulta a mitad del flujo",
        "probabilidad": 3, "impacto": 2,
        "mitigacion": "reintentos con espera exponencial y jitter en src/cliente.py; con_reintentos en la réplica del Bloque 25",
        "supervision": None,
    },
]


def imprimir_matriz(matriz: list[dict] = MATRIZ) -> None:
    for fila in sorted(matriz, key=lambda f: puntaje_riesgo(f["probabilidad"], f["impacto"]), reverse=True):
        p, i = fila["probabilidad"], fila["impacto"]
        marca = " [AL LIMITE]" if esta_en_el_limite(p, i) else ""
        print(f"{puntaje_riesgo(p, i):>2} {categoria_riesgo(p, i):<7} (p={p}, i={i}){marca}")
        print(f"   Riesgo: {fila['riesgo']}")
        print(f"   Mitigación: {fila['mitigacion']}")
        if fila["supervision"]:
            print(f"   Supervisión: {fila['supervision']}")


if __name__ == "__main__":
    imprimir_matriz()
