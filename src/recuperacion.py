"""Recuperación semántica y prompt dinámico con fuente citada (Bloque 26).

Se reconecta al vector store creado por indexar_corpus.py (nunca reindexa) y
arma un prompt con los k chunks más cercanos a la pregunta, numerados para
que el modelo cite cada afirmación como [1], [2]...

Uso: python -m src.recuperacion "¿Cuántas veces se reintenta una llamada?"
"""

import os
import sys

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import ChatGoogleGenerativeAI

from src.indexar_corpus import crear_embeddings
from src.consumir_gemini import MODELO

# Ruta absoluta: si fuera relativa y se ejecutara desde otra carpeta, Chroma
# crearía un índice vacío en silencio.
DIRECTORIO_VECTORSTORE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vectorstore"
)

PROMPT_TEMPLATE = """Responde la pregunta usando SOLO el contexto.
Cita la fuente de cada afirmación con su número entre corchetes, como [1].
Si el contexto no alcanza para responder, dilo explícitamente en vez de inventar.

Contexto:
{contexto}

Pregunta: {pregunta}

Respuesta:"""


def formatear_contexto(chunks: list[Document]) -> tuple[str, dict[int, str]]:
    """Numera los chunks desde 1 y devuelve (contexto, {número: fuente})."""
    bloques = []
    citas = {}
    for numero, chunk in enumerate(chunks, start=1):
        bloques.append(f"[{numero}] {chunk.page_content}")
        citas[numero] = chunk.metadata.get("fuente", "desconocida")
    return "\n\n".join(bloques), citas


def construir_prompt(
    pregunta: str, persist_directory: str = DIRECTORIO_VECTORSTORE, k: int = 3
) -> tuple[str, dict[int, str]]:
    """Recupera los k chunks más cercanos y arma el prompt con sus citas."""
    vectorstore = Chroma(
        persist_directory=persist_directory, embedding_function=crear_embeddings()
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    chunks = retriever.invoke(pregunta)
    contexto, citas = formatear_contexto(chunks)
    return PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta), citas


def responder(pregunta: str, k: int = 3) -> tuple[str, dict[int, str]]:
    prompt, citas = construir_prompt(pregunta, k=k)
    load_dotenv()
    modelo = ChatGoogleGenerativeAI(
        model=MODELO, google_api_key=os.getenv("GEMINI_API_KEY")
    )
    return modelo.invoke(prompt).text, citas


if __name__ == "__main__":
    pregunta = " ".join(sys.argv[1:]) or "¿Qué pasa si recibo un error 429?"
    prompt, citas = construir_prompt(pregunta)
    print(prompt)
    print("\nCitas:", citas)
    respuesta, _ = responder(pregunta)
    print(f"\nRespuesta del modelo:\n{respuesta}")
