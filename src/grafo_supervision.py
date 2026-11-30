"""Supervisión humana con LangGraph antes de activar un prompt (Bloque 32, paso 2).

Activar una versión nueva del prompt en producción es una acción de alto
riesgo: el grafo se detiene con interrupt() hasta que una persona apruebe o
rechace. Solo ese paso se supervisa; proponer y aplicar corren solos.

Demo: python -m src.grafo_supervision
"""

from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from src.registro_prompts import construir_registro_real


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def proponer(estado: EstadoDespliegue) -> dict:
    print(f"Propuesta: activar la versión {estado['huella_nueva']}")
    return {}


def supervisar(estado: EstadoDespliegue) -> dict:
    decision = interrupt({
        "motivo": "aprobar nueva version de prompt en produccion",
        "huella_propuesta": estado["huella_nueva"],
    })
    return {"aprobado": decision}


def aplicar(estado: EstadoDespliegue) -> dict:
    if estado["aprobado"]:
        print(f"version {estado['huella_nueva']} activada")
    else:
        print("rechazada, se mantiene la anterior")
    return {}


def construir_app():
    grafo = StateGraph(EstadoDespliegue)
    grafo.add_node("proponer", proponer)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "proponer")
    grafo.add_edge("proponer", "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    return grafo.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    app = construir_app()
    huella = construir_registro_real().ultima("rag_respuesta")["huella"]

    for thread, decision in (("despliegue-aprobado", True), ("despliegue-rechazado", False)):
        config = {"configurable": {"thread_id": thread}}
        resultado = app.invoke({"huella_nueva": huella, "aprobado": False}, config=config)
        print("¿Interrumpido?", "__interrupt__" in resultado)
        print("Pendiente:", app.get_state(config).interrupts[0].value)
        app.invoke(Command(resume=decision), config=config)
        estado = app.get_state(config)
        print(f"Terminado: next={estado.next}, interrupciones={estado.interrupts}\n")
