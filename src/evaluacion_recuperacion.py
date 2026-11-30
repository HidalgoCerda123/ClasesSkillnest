"""Evaluación de la recuperación: precisión y recall @k (Bloque 27).

Uso: python -m src.evaluacion_recuperacion [k]      (k = 3 por defecto)
Cada corrida guarda un archivo nuevo (resultados_evaluacion.txt, luego
resultados_evaluacion_2.txt, ...) para poder comparar configuraciones.
"""

import os
import sys
from datetime import date

from langchain_chroma import Chroma

from src.indexar_corpus import SOLAPAMIENTO_CHUNK, TAMANO_CHUNK, crear_embeddings
from src.recuperacion import DIRECTORIO_VECTORSTORE

K = 3

# Etiquetado a mano leyendo el corpus ANTES de ver qué devuelve el retriever.
# Los ids son los de crear_ids(): <documento>_<n° de chunk>.
CASOS = [
    {"pregunta": "¿Qué pasa si la API devuelve un error 429?",
     "ids_relevantes": {"manejo_de_errores_2"}},
    {"pregunta": "¿Por qué no se reintenta un error 401?",
     "ids_relevantes": {"manejo_de_errores_1"}},
    {"pregunta": "¿Qué errores se reintentan y cuáles no?",
     "ids_relevantes": {"manejo_de_errores_1", "manejo_de_errores_2", "reintentos_0"}},
    {"pregunta": "¿Cuántas veces se reintenta una llamada?",
     "ids_relevantes": {"reintentos_0"}},
    {"pregunta": "¿Cuánto se espera entre reintentos y para qué sirve el jitter?",
     "ids_relevantes": {"reintentos_1"}},
    {"pregunta": "¿Qué mensaje recibe el usuario si fallan todos los intentos?",
     "ids_relevantes": {"reintentos_2"}},
    {"pregunta": "¿Cuánto cuesta un token de entrada y uno de salida en la prueba?",
     "ids_relevantes": {"calculo_de_costo_1"}},
    {"pregunta": "¿Cómo se acumula el costo total de la sesión?",
     "ids_relevantes": {"calculo_de_costo_2"}},
    {"pregunta": "¿Cómo se responde a un mensaje que es una queja?",
     "ids_relevantes": {"enrutamiento_1"}},
    {"pregunta": "¿Qué responde el sistema si falla la cadena de queja?",
     "ids_relevantes": {"enrutamiento_2"}},
    {"pregunta": "¿Qué porcentaje se devuelve si pasaron 20 días desde la compra?",
     "ids_relevantes": {"agente_1"}},
    {"pregunta": "¿Por qué el reembolso necesita aprobación humana?",
     "ids_relevantes": {"agente_2"}},
    {"pregunta": "¿Dónde queda registrada cada interacción del agente?",
     "ids_relevantes": {"agente_3"}},
    {"pregunta": "¿Por qué un F1 bajo no significa que la respuesta esté mal?",
     "ids_relevantes": {"limites_de_la_metrica_1", "limites_de_la_metrica_2"}},
    {"pregunta": "¿Qué comprueba test_agente_supervision?",
     "ids_relevantes": {"pruebas_2"}},
]


def precision_at_k(recuperados: list[str], relevantes: set[str], k: int) -> float:
    """Fracción de los recuperados (hasta k) que son relevantes; 0.0 si no hay."""
    top = recuperados[:k]
    if not top:
        return 0.0
    return len(set(top) & relevantes) / len(top)


def recall_at_k(recuperados: list[str], relevantes: set[str], k: int) -> float | None:
    """Fracción de los relevantes que se recuperaron; None si no hay relevantes."""
    if not relevantes:
        return None
    return len(set(recuperados[:k]) & relevantes) / len(relevantes)


def promedio(valores: list) -> float:
    validos = [v for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else 0.0


def evaluar_recuperacion(retriever, casos: list[dict], k: int = K) -> dict:
    resultados = []
    for caso in casos:
        chunks = retriever.invoke(caso["pregunta"])
        ids = [c.id for c in chunks][:k]
        resultados.append({
            "pregunta": caso["pregunta"],
            "recuperados": ids,
            "precision": precision_at_k(ids, caso["ids_relevantes"], k),
            "recall": recall_at_k(ids, caso["ids_relevantes"], k),
        })
    return {
        "resultados": resultados,
        "precision": promedio([r["precision"] for r in resultados]),
        "recall": promedio([r["recall"] for r in resultados]),
    }


def formatear(evaluacion: dict, k: int) -> list[str]:
    lineas = [
        f"Fecha: {date.today().isoformat()}",
        f"Configuracion: k={k}, chunk_size={TAMANO_CHUNK}, chunk_overlap={SOLAPAMIENTO_CHUNK}",
    ]
    for r in evaluacion["resultados"]:
        recall = "  n/a" if r["recall"] is None else f"{r['recall']:.2f}"
        lineas.append(f"{r['precision']:.2f} {recall} {r['pregunta']}")
    lineas.append(
        f"promedio -> precision: {evaluacion['precision']:.2f} recall: {evaluacion['recall']:.2f}"
    )
    return lineas


def ruta_nueva(base: str = "resultados_evaluacion") -> str:
    """resultados_evaluacion.txt, o _2, _3... si ya existe: nunca sobrescribe."""
    ruta, n = f"{base}.txt", 2
    while os.path.exists(ruta):
        ruta, n = f"{base}_{n}.txt", n + 1
    return ruta


if __name__ == "__main__":
    k = int(sys.argv[1]) if len(sys.argv) > 1 else K
    vectorstore = Chroma(
        persist_directory=DIRECTORIO_VECTORSTORE, embedding_function=crear_embeddings()
    )
    print(f"Chunks en el vector store: {vectorstore._collection.count()}")
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    lineas = formatear(evaluar_recuperacion(retriever, CASOS, k=k), k)
    print("\n".join(lineas))
    ruta = ruta_nueva()
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write("\n".join(lineas) + "\n")
    print(f"Guardado en {ruta}")
