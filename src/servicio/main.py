"""Capa HTTP del servicio: rutas, tipos y documentación. Sin lógica de negocio.

Arrancar desde la raíz del repo: uvicorn src.servicio.main:app --reload
Documentación automática en http://127.0.0.1:8000/docs
"""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from src.servicio import config, errores, logica
from src.servicio.errores import documentar
from src.servicio.esquemas import (
    CalculoReembolso,
    Clasificacion,
    Consulta,
    EstadoTicket,
    MensajeCliente,
    Respuesta,
    SolicitudReembolso,
)

app = FastAPI(
    title="Asistente de soporte",
    version="0.1.0",
    description="Clasifica mensajes de clientes, responde con la documentación citando "
    "la fuente, consulta tickets y calcula reembolsos.",
)
errores.registrar(app)


@app.get("/salud", tags=["sistema"], summary="Comprobar que el servicio está activo")
def salud():
    # Dice si llegó la clave, sin mostrarla.
    return {"estado": "ok", "entorno": config.entorno(),
            "modelo_configurado": bool(config.clave_gemini())}


@app.post("/consultas", response_model=Respuesta, tags=["consultas"],
          summary="Responder una pregunta con la documentación y sus fuentes",
          responses=documentar(422, 500, 503))
def crear_consulta(consulta: Consulta):
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)


@app.post("/clasificaciones", response_model=Clasificacion, tags=["clasificaciones"],
          summary="Clasificar un mensaje por tipo y prioridad",
          responses=documentar(422, 500, 502, 503))
def crear_clasificacion(mensaje: MensajeCliente):
    try:
        return logica.clasificar(mensaje.mensaje)
    except logica.SalidaInvalida as error:
        raise HTTPException(status_code=502, detail=str(error))


@app.get("/tickets/{numero_ticket}", response_model=EstadoTicket, tags=["tickets"],
         summary="Consultar el estado de un ticket y, si se pide, su historial",
         responses=documentar(404, 422, 500))
def obtener_ticket(
    numero_ticket: Annotated[str, Path(pattern=r"^[Tt]-[0-9]{4}$", description="Número de ticket, como T-1001.")],
    incluir_historial: bool = False,
):
    ticket = logica.estado_ticket(numero_ticket, incluir_historial)
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontró ningún ticket con el número {numero_ticket}.",
        )
    return ticket


@app.post("/reembolsos/calculos", response_model=CalculoReembolso, tags=["reembolsos"],
          summary="Calcular cuánto se devolvería por un producto",
          responses=documentar(422, 500))
def crear_calculo_reembolso(solicitud: SolicitudReembolso):
    return logica.calcular_reembolso(solicitud.precio, solicitud.dias_desde_compra)
