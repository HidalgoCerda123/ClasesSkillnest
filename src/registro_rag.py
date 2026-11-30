"""Latencia y costo del flujo RAG completo (Bloque 28).

Uso: python -m src.registro_rag [--k N] "pregunta"
Cada consulta se mide por etapa y se añade como una línea a
docs/registros_latencia_costo.jsonl (JSON Lines: un objeto por línea).
"""

import json
import os
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI

from src.indexar_corpus import crear_embeddings
from src.recuperacion import DIRECTORIO_VECTORSTORE, PROMPT_TEMPLATE, formatear_contexto
from src.consumir_gemini import MODELO

ARCHIVO_REGISTROS = "docs/registros_latencia_costo.jsonl"


@contextmanager
def medir(tiempos: dict, etapa: str):
    """Guarda en tiempos[etapa] los segundos que tarda el bloque with."""
    inicio = time.perf_counter()
    try:
        yield
    finally:
        tiempos[etapa] = time.perf_counter() - inicio


def registrar_consulta(
    pregunta: str, persist_directory: str = DIRECTORIO_VECTORSTORE, k: int = 3
) -> dict:
    load_dotenv()
    vectorstore = Chroma(
        persist_directory=persist_directory, embedding_function=crear_embeddings()
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    modelo = ChatGoogleGenerativeAI(
        model=MODELO, google_api_key=os.getenv("GEMINI_API_KEY")
    )

    tiempos = {}
    with medir(tiempos, "embed_y_busqueda"):  # embedding de la pregunta (red) + búsqueda local
        chunks = retriever.invoke(pregunta)
    contexto, _ = formatear_contexto(chunks)
    prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)
    with medir(tiempos, "generacion"):
        respuesta = modelo.invoke(prompt)

    uso = getattr(respuesta, "usage_metadata", None)
    tokens = None
    if uso:
        tokens = {
            "input_tokens": uso.get("input_tokens"),
            "output_tokens": uso.get("output_tokens"),
            "total_tokens": uso.get("total_tokens"),
        }
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pregunta": pregunta,
        "k": k,
        "tiempos_ms": {etapa: round(s * 1000, 2) for etapa, s in tiempos.items()},
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
        "tokens": tokens,
    }


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    k = 3
    if argumentos[:1] == ["--k"]:
        k, argumentos = int(argumentos[1]), argumentos[2:]
    pregunta = " ".join(argumentos) or "¿Qué pasa si recibo un error 429?"

    registro = registrar_consulta(pregunta, k=k)
    print(json.dumps(registro, ensure_ascii=False, indent=2))
    with open(ARCHIVO_REGISTROS, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
