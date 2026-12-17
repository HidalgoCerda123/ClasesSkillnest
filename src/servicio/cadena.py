"""La cadena de una consulta, un paso por función (Bloque 39).

recuperar -> construir_prompt -> generar -> empaquetar

El retriever y el modelo entran como parámetros: así cada paso se prueba con
un doble, sin red, clave ni Docker. logica.responder los encadena.
"""

from langchain_core.documents import Document

from src.recuperacion import PROMPT_TEMPLATE, formatear_contexto
from src.servicio import fundamentacion, seguridad
from src.servicio.fundamentacion import CITA, SIN_INFORMACION


def recuperar(retriever, pregunta: str) -> list[Document]:
    """Fragmentos más cercanos a la pregunta. Sin pregunta no se busca nada."""
    if not pregunta.strip():
        return []
    limpios, _ = seguridad.filtrar_fragmentos(list(retriever.invoke(pregunta.strip())))
    return limpios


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


def empaquetar(texto: str, citas: dict[int, str], contexto: str | None = None, secretos=()) -> dict:
    """Forma final de la respuesta: la que espera el esquema Respuesta.

    Con `contexto` se comprueba la salida: nada que muestre el prompt o una clave, y nada
    que no esté fundamentado en ese contexto (si no, «no encuentro» y sin fuentes)."""
    if contexto is not None:
        seguro, _ = seguridad.proteger_salida(texto, secretos)
        if seguro is None:
            return {"respuesta": seguridad.NO_PUEDO, "fuentes": []}
        if fundamentacion.comprobar(seguro, contexto, citas):
            return {"respuesta": SIN_INFORMACION, "fuentes": []}
        texto = seguro
    return {"respuesta": texto, "fuentes": fuentes_citadas(texto, citas)}
