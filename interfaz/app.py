"""Interfaz web mínima del asistente (Bloque 38).

Sirve una página y reenvía las preguntas a la API, cuya dirección llega en
API_URL (en compose: http://api:8000, con el nombre del servicio).
"""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from fastapi import Body, FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
PAGINA = Path(__file__).with_name("index.html")

app = FastAPI(title="Interfaz del asistente de soporte")


def llamar_api(ruta: str, cuerpo: dict | None = None) -> JSONResponse:
    """Reenvía a la API y devuelve su mismo estado y cuerpo."""
    peticion = urllib.request.Request(
        API_URL + ruta,
        data=None if cuerpo is None else json.dumps(cuerpo).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=60) as respuesta:
            return JSONResponse(json.load(respuesta), status_code=respuesta.status)
    except urllib.error.HTTPError as error:
        with error:
            return JSONResponse(json.load(error), status_code=error.code)
    except (OSError, ValueError):  # sin conexión, tiempo agotado o respuesta que no es JSON
        return JSONResponse(
            {"codigo": "api_no_disponible", "mensaje": "No se pudo contactar con el servicio."},
            status_code=502,
        )


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA.read_text(encoding="utf-8")


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.get("/salud-api")
def salud_api():
    return llamar_api("/salud")


@app.post("/preguntar")
def preguntar(cuerpo: dict = Body()):
    return llamar_api("/consultas", cuerpo)
