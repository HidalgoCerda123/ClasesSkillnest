"""Funcionalidad del servicio, sin HTTP (Bloque 35).

Reutiliza lo construido en el Módulo 2. Los recursos que necesitan clave
(modelo y vector store) se crean la primera vez que se usan, no al importar:
así el servicio arranca y muestra /docs sin GEMINI_API_KEY.
"""

import json
import os
import re

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI

from src.agente_con_herramientas import TICKETS, porcentaje_de_reembolso
from src.consumir_gemini import MODELO
from src.indexar_corpus import crear_embeddings
from src.recuperacion import DIRECTORIO_VECTORSTORE, PROMPT_TEMPLATE, formatear_contexto

K = 3
CATEGORIAS = {"pregunta", "queja", "sugerencia"}
PRIORIDADES = {"alta", "media", "baja"}

PROMPT_CLASIFICACION = (
    "Clasifica el siguiente mensaje de soporte. Responde únicamente con un JSON "
    'con las claves "categoria" (pregunta, queja o sugerencia) y "prioridad" '
    "(alta, media o baja).\n\nMensaje: {mensaje}"
)

_modelo = None
_retriever = None


class SalidaInvalida(ValueError):
    """El modelo respondió algo que no cumple el formato esperado."""


def _obtener_modelo():
    global _modelo
    if _modelo is None:
        load_dotenv()
        _modelo = ChatGoogleGenerativeAI(
            model=MODELO, google_api_key=os.getenv("GEMINI_API_KEY")
        )
    return _modelo


def _obtener_retriever():
    global _retriever
    if _retriever is None:
        load_dotenv()
        vectorstore = Chroma(
            persist_directory=DIRECTORIO_VECTORSTORE, embedding_function=crear_embeddings()
        )
        _retriever = vectorstore.as_retriever(search_kwargs={"k": K})
    return _retriever


def fuentes_citadas(texto: str, citas: dict[int, str]) -> list[str]:
    """Documentos de las citas [n] que la respuesta realmente usa, sin repetir."""
    fuentes = []
    for numero in (int(n) for n in re.findall(r"\[(\d+)\]", texto)):
        fuente = citas.get(numero)
        if fuente and fuente not in fuentes:
            fuentes.append(fuente)
    return fuentes


def responder(pregunta: str) -> tuple[str, list[str]]:
    """Responde con la documentación y devuelve (texto, fuentes citadas)."""
    chunks = _obtener_retriever().invoke(pregunta)
    contexto, citas = formatear_contexto(chunks)
    prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)
    texto = _obtener_modelo().invoke(prompt).text
    return texto, fuentes_citadas(texto, citas)


def extraer_clasificacion(salida: str) -> dict:
    """Convierte la salida del modelo en {'categoria', 'prioridad'} o falla.

    Quita el bloque de código (```json ... ```) con que el modelo suele
    envolver el JSON y valida claves y valores."""
    limpio = re.sub(r"^```(?:json)?\s*|\s*```$", "", salida.strip())
    try:
        datos = json.loads(limpio)
    except json.JSONDecodeError as error:
        raise SalidaInvalida("La salida no es JSON válido.") from error
    if not isinstance(datos, dict) or set(datos) != {"categoria", "prioridad"}:
        raise SalidaInvalida("El JSON no tiene exactamente las claves categoria y prioridad.")
    if datos["categoria"] not in CATEGORIAS or datos["prioridad"] not in PRIORIDADES:
        raise SalidaInvalida("El JSON tiene valores fuera de las opciones permitidas.")
    return datos


def clasificar(mensaje: str) -> dict:
    salida = _obtener_modelo().invoke(PROMPT_CLASIFICACION.format(mensaje=mensaje)).text
    return extraer_clasificacion(salida)


def estado_ticket(numero_ticket: str, incluir_historial: bool = False):
    """Estado del ticket, o None si no existe."""
    numero = numero_ticket.strip().upper()
    ticket = TICKETS.get(numero)
    if ticket is None:
        return None
    return {
        "numero_ticket": numero,
        "estado": ticket["actual"],
        "historial": list(ticket["historial"]) if incluir_historial else None,
    }


def calcular_reembolso(precio: float, dias_desde_compra: int) -> dict:
    porcentaje = porcentaje_de_reembolso(dias_desde_compra)
    if porcentaje is None:
        return {
            "corresponde": False, "porcentaje": 0, "monto": 0.0,
            "mensaje": "Han pasado más de 30 días: ya no corresponde reembolso.",
        }
    monto = precio * porcentaje / 100
    return {
        "corresponde": True, "porcentaje": porcentaje, "monto": monto,
        "mensaje": f"Corresponde un reembolso del {porcentaje}%: ${monto:.0f}.",
    }
