"""Formato de error único del servicio: {"codigo": ..., "mensaje": ...} (Bloque 36)."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from src.servicio.config import ClaveNoConfigurada
from src.servicio.esquemas import ErrorRespuesta

registro = logging.getLogger("servicio")

CODIGOS = {
    400: "cuerpo_ilegible",
    404: "no_encontrado",
    405: "metodo_no_permitido",
    422: "entrada_invalida",
    500: "error_interno",
    502: "salida_invalida_del_modelo",
    503: "modelo_no_configurado",
}

DESCRIPCIONES = {
    404: "El recurso pedido no existe.",
    422: "La entrada no cumple las restricciones (campos, formato o JSON).",
    500: "Error interno. El detalle queda solo en los registros del servidor.",
    502: "El modelo devolvió una salida con formato inválido.",
    503: "El servicio arrancó sin la clave del modelo (GEMINI_API_KEY).",
}

# Qué pedirle al cliente cuando el campo falta o viene vacío.
CAMPOS_OBLIGATORIOS = {
    "pregunta": "Escribe la pregunta.",
    "mensaje": "Escribe el mensaje del cliente.",
}


def documentar(*estados: int) -> dict:
    """Valor de `responses` para que cada endpoint muestre sus errores en /docs."""
    return {estado: {"model": ErrorRespuesta, "description": DESCRIPCIONES[estado]}
            for estado in estados}


def _respuesta(estado: int, mensaje: str, cabeceras=None) -> JSONResponse:
    return JSONResponse(
        status_code=estado,
        content={"codigo": CODIGOS.get(estado, "error_http"), "mensaje": mensaje},
        headers=cabeceras,
    )


def _explicar(error: dict) -> str:
    """Traduce un error de Pydantic a una frase para el cliente."""
    tipo, ubicacion, contexto = error["type"], error["loc"], error.get("ctx", {})
    if tipo == "json_invalid":
        return "El cuerpo no es un JSON válido."
    if ubicacion == ("body",):
        return "El cuerpo debe ser un objeto JSON con los campos del endpoint."
    campo = str(ubicacion[-1])
    if tipo in ("missing", "string_too_short") and campo in CAMPOS_OBLIGATORIOS:
        return CAMPOS_OBLIGATORIOS[campo]
    if tipo == "string_pattern_mismatch" and campo == "numero_ticket":
        return "El número de ticket debe tener el formato T-1001."
    frases = {
        "missing": "falta este campo.",
        "string_type": "debe ser un texto.",
        "string_too_long": f"no puede superar {contexto.get('max_length')} caracteres.",
        "float_type": "debe ser un número.",
        "float_parsing": "debe ser un número.",
        "finite_number": "debe ser un número finito.",
        "int_type": "debe ser un número entero.",
        "int_parsing": "debe ser un número entero.",
        "int_from_float": "debe ser un número entero.",
        "bool_parsing": "debe ser true o false.",
        "greater_than_equal": f"debe ser mayor o igual que {contexto.get('ge')}.",
    }
    return f"{campo}: {frases.get(tipo, 'valor no válido.')}"


def registrar(app: FastAPI) -> None:
    """Instala los manejadores de error en la aplicación."""

    @app.exception_handler(RequestValidationError)
    async def entrada_invalida(peticion: Request, error: RequestValidationError):
        return _respuesta(422, " ".join(_explicar(e) for e in error.errors()))

    @app.exception_handler(HTTPException)
    async def error_http(peticion: Request, error: HTTPException):
        # Los 404 de ruta y los 405 los genera Starlette con el texto en inglés.
        mensaje = {"Not Found": "La ruta no existe.",
                   "Method Not Allowed": "Método no permitido en esta ruta.",
                   "There was an error parsing the body":
                       "No se pudo leer el cuerpo: envíalo como JSON en UTF-8."}.get(error.detail, error.detail)
        return _respuesta(error.status_code, mensaje, error.headers)

    @app.exception_handler(ClaveNoConfigurada)
    async def sin_clave(peticion: Request, error: ClaveNoConfigurada):
        return _respuesta(503, str(error))

    @app.exception_handler(Exception)
    async def error_interno(peticion: Request, error: Exception):
        registro.error("Error no controlado en %s %s", peticion.method, peticion.url.path, exc_info=error)
        return _respuesta(500, "Ocurrió un error interno. Inténtalo de nuevo más tarde.")
