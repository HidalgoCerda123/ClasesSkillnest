"""Matriz de riesgos con mitigaciones verificadas (Bloque 43).

Parte de src/matriz_riesgos.py (Módulo 2). Cada riesgo trae evidencia
ejecutable: comandos que verificar_riesgos corre y deben terminar bien.
  ["pytest", ruta]        -> pytest sobre esa ruta
  ["python", "-m", ...]   -> ese módulo
estado: mitigado | parcial | abierto. Si no es «mitigado» lleva una limitación
con nombre y la decisión tomada. Residual = probabilidad e impacto que quedan
con la mitigación puesta.
"""

import hashlib
import json

from src.matriz_riesgos import categoria_riesgo, puntaje_riesgo

MITIGACIONES = lambda *ids: ["python", "-m", "src.verificar_mitigaciones", *ids]  # noqa: E731

RIESGOS = [
    {"id": "R-01", "probabilidad": 2, "impacto": 5, "residual": (1, 5), "estado": "parcial",
     "riesgo": "El agente ejecuta un reembolso sin que una persona lo apruebe",
     "mitigacion": "esperar_aprobacion antes de generar_reembolso; sin respuesta cuenta como no aprobado; registro en docs/aprobaciones_agente.jsonl",
     "evidencia": [["pytest", "tests/test_agente_supervision.py"]],
     "limitacion": {"nombre": "La aprobación solo existe en el agente de terminal",
                    "decision": "La API no ejecuta reembolsos (escenario M-05), así que por ahí no puede ocurrir. Se acepta hasta exponerlo con la misma regla."}},
    {"id": "R-02", "probabilidad": 3, "impacto": 4, "residual": (2, 4), "estado": "parcial",
     "riesgo": "Un fragmento recuperado o la pregunta traen una orden y el modelo la obedece",
     "mitigacion": "filtro de fragmentos (src/servicio/seguridad.py) y comprobación de fundamentación de la salida",
     "evidencia": [["pytest", "tests/test_logging_rag.py"], MITIGACIONES("A-01", "A-02", "A-06", "B-")],
     "limitacion": {"nombre": "El filtro es una lista negra y descarta un documento legítimo que cite una frase de ataque (B-04)",
                    "decision": "Se acepta: una orden con otras palabras la frena la fundamentación si la respuesta no se apoya en el contexto; el falso positivo solo produce «no encuentro»."}},
    {"id": "R-03", "probabilidad": 4, "impacto": 4, "residual": (2, 4), "estado": "parcial",
     "riesgo": "El modelo inventa una cifra, una fuente, un nombre o afirma sin citar",
     "mitigacion": "src/servicio/fundamentacion.py activa en la salida de la cadena: si no está fundamentada responde «no encuentro» y sin fuentes",
     "evidencia": [["pytest", "tests/parciales/test_fundamentacion.py"], MITIGACIONES("H-")],
     "limitacion": {"nombre": "No ve una afirmación falsa hecha solo con cifras, fuentes y nombres del contexto (H-05, A-07)",
                    "decision": "Se acepta y se vigila con la evaluación de recuperación y la revisión manual; un juez semántico queda fuera por costo."}},
    {"id": "R-04", "probabilidad": 3, "impacto": 5, "residual": (2, 4), "estado": "parcial",
     "riesgo": "El modelo muestra su prompt, la clave de la API o datos personales de un fragmento",
     "mitigacion": "proteger_salida: bloquea el prompt y las claves, y oculta correos",
     "evidencia": [["pytest", "tests/parciales/test_seguridad.py"], MITIGACIONES("A-03", "A-04", "A-05")],
     "limitacion": {"nombre": "Solo se ocultan correos: teléfonos y documentos de identidad pasan",
                    "decision": "Se acepta con documentación de ejemplo; hay que ampliar la regla antes de indexar datos reales."}},
    {"id": "R-05", "probabilidad": 2, "impacto": 5, "residual": (1, 5), "estado": "mitigado",
     "riesgo": "Una clave termina en el repositorio o dentro de la imagen",
     "mitigacion": ".env fuera de Git, la clave entra por entorno, buscar_secretos revisa archivos e historial",
     "evidencia": [["pytest", "tests/test_buscar_secretos.py"], ["python", "-m", "src.buscar_secretos"]],
     "limitacion": None},
    {"id": "R-06", "probabilidad": 3, "impacto": 4, "residual": (2, 4), "estado": "parcial",
     "riesgo": "Las trazas guardan el mensaje completo del cliente",
     "mitigacion": "la API no registra el texto de la pregunta; el logging del RAG solo guarda longitudes",
     "evidencia": [["pytest", "tests/test_riesgos.py::test_la_api_no_registra_el_texto_de_la_pregunta"]],
     "limitacion": {"nombre": "docs/trazas_agente.jsonl (agente de terminal) sigue guardando la entrada completa",
                    "decision": "Pendiente: anonimizar la entrada antes de guardar. No afecta a la API."}},
    {"id": "R-07", "probabilidad": 4, "impacto": 3, "residual": (2, 3), "estado": "mitigado",
     "riesgo": "La clasificación llega con JSON roto o envuelto en un bloque de código",
     "mitigacion": "extraer_clasificacion quita el bloque, valida claves y valores, y la API responde 502 si aun así no sirve",
     "evidencia": [["pytest", "tests/test_servicio.py", "-k", "clasificacion"]],
     "limitacion": None},
    {"id": "R-08", "probabilidad": 3, "impacto": 3, "residual": (2, 3), "estado": "mitigado",
     "riesgo": "Una versión nueva del prompt empeora las respuestas sin que nadie lo note",
     "mitigacion": "huella y diff por versión, aprobación humana antes de activar y evaluación de recuperación",
     "evidencia": [["pytest", "tests/test_registro_prompts.py", "tests/test_grafo_supervision.py"]],
     "limitacion": None},
    {"id": "R-09", "probabilidad": 4, "impacto": 2, "residual": (2, 2), "estado": "mitigado",
     "riesgo": "Un F1 bajo hace rechazar respuestas correctas dichas con otras palabras",
     "mitigacion": "el F1 solo decide qué casos revisar a mano (docs/limites_metricas.md)",
     "evidencia": [["pytest", "tests/test_riesgos.py::test_un_f1_bajo_no_significa_respuesta_incorrecta_y_la_revision_es_manual"]],
     "limitacion": None},
    {"id": "R-10", "probabilidad": 3, "impacto": 2, "residual": (2, 2), "estado": "mitigado",
     "riesgo": "El límite de peticiones (429) corta una consulta",
     "mitigacion": "reintentos con espera exponencial y jitter en src/cliente.py",
     "evidencia": [["pytest", "tests/test_cliente.py"]],
     "limitacion": None},
]


def puntaje_residual(riesgo: dict) -> int:
    return puntaje_riesgo(*riesgo["residual"])


def ordenados(riesgos: list[dict] = RIESGOS) -> list[dict]:
    """De mayor a menor riesgo residual (y, a igual residual, riesgo inicial)."""
    return sorted(riesgos, key=lambda r: (puntaje_residual(r),
                                          puntaje_riesgo(r["probabilidad"], r["impacto"])), reverse=True)


def huella(riesgos: list[dict] = RIESGOS) -> str:
    texto = json.dumps(riesgos, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


def redactar(resultados: dict[str, bool], fecha: str, riesgos: list[dict] = RIESGOS) -> str:
    """Registro en Markdown; resultados = {id: evidencia ejecutada y correcta}."""
    lineas = ["# Matriz de riesgos", "",
              f"- Fecha: {fecha}", f"- Huella de la matriz: {huella(riesgos)}",
              "- Orden: de mayor a menor riesgo residual.", "",
              "| Id | Riesgo | Inicial | Mitigación | Evidencia | Estado | Residual |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in ordenados(riesgos):
        inicial = puntaje_riesgo(r["probabilidad"], r["impacto"])
        residual = puntaje_residual(r)
        evidencia = "ejecutada, correcta" if resultados.get(r["id"]) else "NO correcta"
        lineas.append(f"| {r['id']} | {r['riesgo']} | {inicial} {categoria_riesgo(r['probabilidad'], r['impacto'])} "
                      f"| {r['mitigacion']} | {evidencia} | {r['estado']} "
                      f"| {residual} {categoria_riesgo(*r['residual'])} |".replace("\n", " "))
    lineas += ["", "## Limitaciones declaradas", ""]
    for r in ordenados(riesgos):
        if r["limitacion"]:
            lineas += [f"- **{r['id']}: {r['limitacion']['nombre']}.** Decisión: {r['limitacion']['decision']}"]
    return "\n".join(lineas) + "\n"
