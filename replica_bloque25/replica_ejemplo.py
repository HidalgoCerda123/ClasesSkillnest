"""Réplica guiada del Bloque 25: indexación del corpus de devoluciones.

Sin entrega ni commit. Se ejecuta desde cualquier carpeta:
    python replica_bloque25/replica_ejemplo.py
Usa su propia carpeta vectorstore_ejemplo/ (distinta de vectorstore/).
"""

import os
import shutil
import time

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

MODELO_EMBEDDINGS = "models/gemini-embedding-001"
COLECCION = "corpus_ejemplo"
# Ruta absoluta: idéntica en indexación y consulta, sin depender del cwd.
PERSIST_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vectorstore_ejemplo")

corpus_ejemplo = [
    "Los pedidos se pueden cancelar dentro de las primeras 24 horas despues de realizados, sin costo adicional.",
    "Las devoluciones se aceptan hasta 30 dias despues de la entrega, siempre que el producto este sin usar.",
    "El reembolso se procesa en un plazo de 5 a 10 dias habiles despues de recibir el producto devuelto.",
    "Los productos en oferta o liquidacion no tienen devolucion, salvo defecto de fabrica.",
    "El envio de una devolucion corre por cuenta del cliente, excepto cuando el producto llego danado.",
]


def crear_embeddings():
    # La clave vive en GEMINI_API_KEY (la librería por defecto busca GOOGLE_API_KEY).
    return GoogleGenerativeAIEmbeddings(
        model=MODELO_EMBEDDINGS, google_api_key=os.getenv("GEMINI_API_KEY")
    )


def partir(corpus, chunk_size=150, chunk_overlap=20):
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return splitter.create_documents(corpus)


def con_reintentos(operacion, max_intentos=4, espera_inicial=5):
    espera = espera_inicial
    for intento in range(1, max_intentos + 1):
        try:
            return operacion()
        except Exception as error:
            mensaje = str(error)
            es_limite = "429" in mensaje or "RESOURCE_EXHAUSTED" in mensaje
            if not es_limite or intento == max_intentos:
                raise
            print(f"Límite de peticiones alcanzado. Reintento {intento} de {max_intentos - 1} en {espera} s...")
            time.sleep(espera)
            espera *= 2


def indexar_corpus(corpus, persist_directory, chunk_size=150, chunk_overlap=20):
    chunks = partir(corpus, chunk_size, chunk_overlap)
    embeddings = crear_embeddings()
    # from_documents agrega a lo existente: se limpia para que re-indexar no duplique.
    shutil.rmtree(persist_directory, ignore_errors=True)
    vectorstore = con_reintentos(
        lambda: Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            collection_name=COLECCION,
            persist_directory=persist_directory,
        )
    )
    print(f"Indexados {len(chunks)} chunks en {os.path.basename(persist_directory)}/")
    return vectorstore


def cargar_vectorstore(persist_directory):
    return Chroma(
        collection_name=COLECCION,
        persist_directory=persist_directory,
        embedding_function=crear_embeddings(),
    )


def verificar_integridad(chunks, corpus):
    """Chequeo local y gratuito antes de gastar peticiones de embeddings."""
    textos = [c.page_content for c in chunks]
    print("Largos de chunks:", [len(t) for t in textos])
    print("chunks vacíos:", [t for t in textos if not t.strip()])
    print("hay duplicados:", len(set(textos)) != len(textos))
    print(f"total de caracteres en chunks = {sum(map(len, textos))} (corpus original: {sum(map(len, corpus))})")


if __name__ == "__main__":
    chunks = partir(corpus_ejemplo)
    print(f"{len(chunks)} chunks generados")
    verificar_integridad(chunks, corpus_ejemplo)

    try:
        indexar_corpus(corpus_ejemplo, PERSIST_DIR)
    except Exception as error:
        mensaje = str(error)
        if "429" in mensaje or "RESOURCE_EXHAUSTED" in mensaje:
            raise SystemExit("Límite de peticiones (429): espera un momento y vuelve a ejecutar.")
        if "API key" in mensaje or "API_KEY" in mensaje:
            raise SystemExit("Clave rechazada o ausente: revisa GEMINI_API_KEY en .env.")
        raise

    # Paso 5: reconectar (en un proceso nuevo bastaría con cargar_vectorstore).
    print("Persistencia, chunks guardados:", cargar_vectorstore(PERSIST_DIR)._collection.count())
