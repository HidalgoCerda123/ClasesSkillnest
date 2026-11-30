"""Verifica el servicio con los criterios de aceptación de MI ficha (Bloque 35).

Usa TestClient (sin levantar servidor). Las comprobaciones CA-01, CA-05 y CA-06
llaman al modelo real, así que necesitan GEMINI_API_KEY.

Uso (desde la raíz del repo): python -m src.verificar_servicio

Fuera de este hito (ver docs/ficha_diseno_funcional.md, sección 5):
CA-08 y CA-09 (RF-05, aprobación humana por API) son del hito H3, y
CA-10 a CA-13 (métricas, contenedor y pruebas) son de los hitos H4 a H6.
"""

import re
import sys

from fastapi.testclient import TestClient

from src.servicio.esquemas import (
    CalculoReembolso,
    Clasificacion,
    Consulta,
    EstadoTicket,
    MensajeCliente,
    Respuesta,
    SolicitudReembolso,
)
from src.servicio.main import app

cliente = TestClient(app)

MODELOS = [Consulta, Respuesta, MensajeCliente, Clasificacion, EstadoTicket,
           SolicitudReembolso, CalculoReembolso]
FRASES_SIN_INFORMACION = ("no alcanza", "no hay información", "no tengo información", "no encuentro")


def docs_navegables():
    respuesta = cliente.get("/docs")
    rutas = cliente.get("/openapi.json").json()["paths"]
    return (respuesta.status_code == 200 and len(rutas) >= 5,
            f"/docs responde {respuesta.status_code} y /openapi.json lista {len(rutas)} rutas")


def campos_documentados():
    sin_descripcion = [f"{m.__name__}.{campo}" for m in MODELOS
                       for campo, info in m.model_fields.items() if not info.description]
    return (not sin_descripcion,
            "todos los campos tienen description" if not sin_descripcion
            else f"sin description: {', '.join(sin_descripcion)}")


def ca_01():
    """CA-01 (RF-01): JSON con exactamente categoria y prioridad; categoria = pregunta."""
    r = cliente.post("/clasificaciones", json={"mensaje": "¿Dónde descargo la factura de mi último pedido?"})
    datos = r.json()
    ok = r.status_code == 200 and set(datos) == {"categoria", "prioridad"} and datos["categoria"] == "pregunta"
    return ok, f"{r.status_code} {datos}"


def ca_02():
    """CA-02 (RF-01), caso negativo: mensaje vacío, sin clasificación y con error que lo pide."""
    r = cliente.post("/clasificaciones", json={"mensaje": ""})
    detalle = r.json()["detail"][0]["msg"]
    ok = r.status_code == 422 and "categoria" not in r.text and "Escribe el mensaje" in detalle
    return ok, f"{r.status_code} {detalle}"


def ca_03():
    """CA-03 (RF-02): estado de T-1001 con sus tres pasos de historial."""
    r = cliente.get("/tickets/T-1001", params={"incluir_historial": True})
    datos = r.json()
    ok = (r.status_code == 200 and datos["estado"] == "en revisión por el equipo técnico"
          and datos["historial"] == ["creado", "asignado a soporte técnico", "en revisión"])
    return ok, f"{r.status_code} {datos}"


def ca_04():
    """CA-04 (RF-02), caso negativo: T-9999 no existe y no se inventa ningún estado."""
    r = cliente.get("/tickets/T-9999")
    ok = r.status_code == 404 and "No se encontró ningún ticket" in r.json()["detail"] and "estado" not in r.text
    return ok, f"{r.status_code} {r.json()}"


def ca_05():
    """CA-05 (RF-03): indica 3 veces y cita reintentos.md."""
    r = cliente.post("/consultas", json={"pregunta": "¿Cuántas veces se reintenta una llamada?"})
    datos = r.json()
    ok = r.status_code == 200 and "3" in datos["respuesta"] and "reintentos.md" in datos["fuentes"]
    return ok, f"{r.status_code} fuentes={datos.get('fuentes')} | {datos.get('respuesta', '')[:80]}"


def ca_06():
    """CA-06 (RF-03), caso negativo: fuera de la documentación, sin citas y diciéndolo."""
    r = cliente.post("/consultas", json={"pregunta": "¿Cuál es la capital de Francia?"})
    datos = r.json()
    texto = datos["respuesta"].lower()
    ok = (r.status_code == 200 and datos["fuentes"] == [] and not re.search(r"\[\d+\]", texto)
          and any(f in texto for f in FRASES_SIN_INFORMACION))
    return ok, f"{r.status_code} fuentes={datos.get('fuentes')} | {datos.get('respuesta', '')[:80]}"


def ca_07():
    """CA-07 (RF-04): 50000 a 5 días = $50000; a 20 días = $40000; a 45 días no corresponde."""
    montos = []
    for dias in (5, 20, 45):
        r = cliente.post("/reembolsos/calculos", json={"precio": 50000, "dias_desde_compra": dias})
        montos.append(r.json())
    ok = (montos[0]["monto"] == 50000 and montos[1]["monto"] == 40000
          and montos[2]["corresponde"] is False and "ya no corresponde" in montos[2]["mensaje"])
    return ok, " | ".join(m["mensaje"] for m in montos)


COMPROBACIONES = [docs_navegables, campos_documentados, ca_01, ca_02, ca_03, ca_04, ca_05, ca_06, ca_07]

if __name__ == "__main__":
    fallos = 0
    for comprobacion in COMPROBACIONES:
        try:
            ok, evidencia = comprobacion()
        except Exception as error:
            ok, evidencia = False, f"excepción {type(error).__name__}: {error}"
        fallos += not ok
        print(f"[{'OK' if ok else 'FALLA'}] {comprobacion.__name__}: {evidencia}")
    print(f"\n{len(COMPROBACIONES) - fallos} de {len(COMPROBACIONES)} comprobaciones correctas")
    sys.exit(1 if fallos else 0)
