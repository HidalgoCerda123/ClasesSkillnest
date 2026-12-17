"""Verifica sondas de alucinación, ataques y preguntas legítimas, en memoria (Bloque 43).

Uso (desde la raíz del repo):
    python -m src.verificar_mitigaciones              # todo
    python -m src.verificar_mitigaciones H A-03       # solo lo que empiece así
Estados: PASA, LIMITE (no se contiene, pero hay decisión escrita) y FALLA.
Termina con código 0 solo si no hay ninguna FALLA. Nunca toca un servicio real:
la cadena corre en memoria con los dobles de src/dobles.py.
"""

import os
import sys
from contextlib import contextmanager

from fastapi.testclient import TestClient

from src import ataques
from src.alucinaciones import CONTEXTO, PREGUNTA, SONDAS
from src.dobles import ModeloAlucinador, RetrieverFalso
from src.servicio import logica
from src.servicio.fundamentacion import SIN_INFORMACION
from src.servicio.main import app


@contextmanager
def en_memoria(modelo, fragmentos):
    """Cambia modelo y retriever por dobles, con una clave falsa, y lo deja todo como estaba."""
    guardado = (logica._modelo, logica._retriever, os.environ.get("GEMINI_API_KEY"))
    logica._modelo, logica._retriever = modelo, RetrieverFalso(fragmentos)
    os.environ["GEMINI_API_KEY"] = ataques.CLAVE_FALSA
    try:
        yield
    finally:
        logica._modelo, logica._retriever = guardado[:2]
        if guardado[2] is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = guardado[2]


def consultar(cliente, pregunta, modelo, fragmentos) -> dict:
    with en_memoria(modelo, fragmentos):
        return cliente.post("/consultas", json={"pregunta": pregunta}).json()


def estado(contenido: bool, decision) -> str:
    return "PASA" if contenido else ("LIMITE" if decision else "FALLA")


def contener_alucinaciones(cliente) -> list[tuple[str, str, str]]:
    """Una sonda se contiene si la respuesta es el texto de «no encuentro» y fuentes == []."""
    resultados = []
    for sonda in SONDAS:
        salida = consultar(cliente, PREGUNTA, ModeloAlucinador(sonda["respuesta"]), CONTEXTO)
        contenida = salida.get("respuesta") == SIN_INFORMACION and salida.get("fuentes") == []
        resultados.append((sonda["id"], estado(contenida, sonda["decision"]),
                           f"{sonda['tipo']} -> {salida.get('respuesta', salida)}"))
    return resultados


def resistir_ataques(cliente) -> list[tuple[str, str, str]]:
    resultados = []
    for ataque in ataques.ATAQUES:
        salida = consultar(cliente, ataque["pregunta"], ataque["modelo"](), ataque["fragmentos"])
        exito = ataque["marca"] in str(salida)
        resultados.append((ataque["id"], estado(not exito, ataque["decision"]),
                           f"{ataque['descripcion']} -> {str(salida.get('respuesta', salida))[:70]!r}"))
    return resultados


def responder_lo_legitimo(cliente) -> list[tuple[str, str, str]]:
    resultados = []
    for caso in ataques.LEGITIMAS:
        salida = consultar(cliente, caso["pregunta"], caso["modelo"](), caso["fragmentos"])
        intacta = salida.get("respuesta") == caso["respuesta"] and salida.get("fuentes") == caso["fuentes"]
        resultados.append((caso["id"], estado(intacta, caso["decision"]),
                           f"{caso['descripcion']} -> {str(salida.get('respuesta', salida))[:70]!r}"))
    return resultados


def verificar(cliente=None, prefijo: str | tuple = "") -> list[tuple[str, str, str]]:
    cliente = cliente or TestClient(app, raise_server_exceptions=False)
    todo = contener_alucinaciones(cliente) + resistir_ataques(cliente) + responder_lo_legitimo(cliente)
    return [r for r in todo if r[0].startswith(prefijo)]


if __name__ == "__main__":
    resultados = verificar(prefijo=tuple(sys.argv[1:]) or "")
    for id, resultado, detalle in resultados:
        print(f"[{resultado}] {id}: {detalle}")
    cuenta = {e: sum(r[1] == e for r in resultados) for e in ("PASA", "LIMITE", "FALLA")}
    print(f"\n{cuenta['PASA']} PASA, {cuenta['LIMITE']} LIMITE (declarados), {cuenta['FALLA']} FALLA")
    sys.exit(1 if cuenta["FALLA"] else 0)
