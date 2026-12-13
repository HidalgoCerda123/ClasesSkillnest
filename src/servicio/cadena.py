"""La cadena de una consulta, un paso por función (Bloque 39).

recuperar -> construir_prompt -> generar -> empaquetar

El retriever y el modelo entran como parámetros: así cada paso se prueba con
un doble, sin red, clave ni Docker. logica.responder los encadena.
"""

import re

from langchain_core.documents import Document

from src.recuperacion import PROMPT_TEMPLATE, formatear_contexto

# Una cita puede venir sola ([1]) o agrupada ([1, 2]).
CITA = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


def recuperar(retriever, pregunta: str) -> list[Document]:
    """Fragmentos más cercanos a la pregunta. Sin pregunta no se busca nada."""
    if not pregunta.strip():
        return []
    return list(retriever.invoke(pregunta.strip()))


def construir_prompt(pregunta: str, fragmentos: list[Document]) -> tuple[str, dict[int, str]]:
    """Devuelve el prompt y el mapa {número de cita: fuente}."""
    contexto, citas = formatear_contexto(fragmentos)
    return PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta), citas


def generar(modelo, prompt: str) -> str:
    """Texto que responde el modelo, sin espacios sobrantes."""
    return modelo.invoke(prompt).text.strip()


def fuentes_citadas(texto: str, citas: dict[int, str]) -> list[str]:
    """Documentos de las citas que la respuesta realmente usa, sin repetir."""
    fuentes = []
    for grupo in CITA.findall(texto):
        for numero in grupo.split(","):
            fuente = citas.get(int(numero))
            if fuente and fuente not in fuentes:
                fuentes.append(fuente)
    return fuentes


def empaquetar(texto: str, citas: dict[int, str]) -> dict:
    """Forma final de la respuesta: la que espera el esquema Respuesta."""
    return {"respuesta": texto, "fuentes": fuentes_citadas(texto, citas)}
