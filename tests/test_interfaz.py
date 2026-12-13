import io
import urllib.error

from fastapi.testclient import TestClient

from interfaz import app as interfaz

cliente = TestClient(interfaz.app)


def test_sirve_la_pagina_y_su_salud():
    assert "Asistente de soporte" in cliente.get("/").text
    assert cliente.get("/salud").json() == {"estado": "ok"}


def test_reenvia_el_error_de_la_api_sin_cambiarlo(monkeypatch):
    def falla(peticion, timeout):
        cuerpo = io.BytesIO(b'{"codigo": "entrada_invalida", "mensaje": "Escribe la pregunta."}')
        raise urllib.error.HTTPError(peticion.full_url, 422, "x", {}, cuerpo)

    monkeypatch.setattr(interfaz.urllib.request, "urlopen", falla)
    r = cliente.post("/preguntar", json={"pregunta": ""})
    assert r.status_code == 422 and r.json()["mensaje"] == "Escribe la pregunta."


def test_api_caida_da_502(monkeypatch):
    def sin_conexion(peticion, timeout):
        raise urllib.error.URLError("rechazada")

    monkeypatch.setattr(interfaz.urllib.request, "urlopen", sin_conexion)
    r = cliente.post("/preguntar", json={"pregunta": "hola"})
    assert r.status_code == 502 and r.json()["codigo"] == "api_no_disponible"
