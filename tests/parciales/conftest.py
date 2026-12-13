"""Aislamiento de las pruebas parciales: sin entorno real y sin red."""

import socket

import pytest

from src.servicio import config


@pytest.fixture(autouse=True)
def aislado(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ENTORNO", raising=False)
    # config lee el .env: aquí no debe hacerlo.
    monkeypatch.setattr(config, "load_dotenv", lambda *a, **k: False)

    def sin_red(*a, **k):
        raise AssertionError("Una prueba parcial intentó usar la red.")

    monkeypatch.setattr(socket.socket, "connect", sin_red)
