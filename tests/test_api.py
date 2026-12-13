"""Recorre toda la tabla de casos desde dentro, con TestClient (Bloque 36).

El modelo se sustituye para que la suite no necesite GEMINI_API_KEY; las
respuestas reales se prueban desde fuera con `python -m src.cliente_externo`.
"""

import pytest
from fastapi.testclient import TestClient

from src.casos import CASOS, ejecutar_caso
from src.servicio import logica
from src.servicio.main import app


@pytest.fixture(autouse=True)
def modelo_simulado(monkeypatch):
    monkeypatch.setattr(logica, "clasificar",
                        lambda mensaje: {"categoria": "pregunta", "prioridad": "baja"})
    monkeypatch.setattr(logica, "responder",
                        lambda pregunta: ("hasta 3 veces [1]", ["reintentos.md"]))


@pytest.mark.parametrize("caso", CASOS, ids=[caso["id"] for caso in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(TestClient(app), caso)
    assert ok, f"{caso['descripcion']}: esperado {caso['estado']}, llegó {estado} {cuerpo}"
