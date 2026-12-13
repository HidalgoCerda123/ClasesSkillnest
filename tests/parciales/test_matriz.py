"""Pruebas del ejecutor de la matriz, con un envío falso (sin red)."""

import httpx2

from src.ejecutar_matriz import ejecutar, hallazgos_anteriores, huella, redactar
from src.matriz_pruebas import MATRIZ
from src.verificar_matriz import revisar

FILA = {"id": "M-01", "tipo": "válido", "cubre": ["RF-01"], "escenario": "a | b",
        "peticion": {"destino": "api", "metodo": "GET", "ruta": "/x"},
        "esperado": {"estado": 200, "contiene": ["hola"]}}
DESTINOS = {"api": "http://servicio"}


def responde(estado, texto):
    return lambda metodo, url, **k: httpx2.Response(estado, text=texto)


def test_cumple_cuando_la_respuesta_es_la_esperada():
    assert ejecutar(FILA, DESTINOS, responde(200, "hola"))["cumple"] is True


def test_limite_es_capaz_de_fallar_y_dice_por_que():
    resultado = ejecutar(FILA, DESTINOS, responde(500, "nada"))
    assert resultado["cumple"] is False
    assert "estado 500" in resultado["ocurrido"] and "no dice «hola»" in resultado["ocurrido"]


def test_limite_sin_servicio_es_una_falla_no_una_excepcion():
    def caido(*a, **k):
        raise httpx2.ConnectError("rechazada")

    assert ejecutar(FILA, DESTINOS, caido)["ocurrido"] == "sin respuesta (ConnectError)"


def test_regenerar_conserva_el_hallazgo_escrito():
    falla = [{"cumple": False, "ocurrido": "x"}]
    primero = redactar([FILA], falla, "hoy")
    escrito = primero.replace("[COMPLETAR]", "defecto", 1)
    assert "- Causa: defecto" in hallazgos_anteriores(redactar([FILA], falla, "mañana", escrito))["M-01"]


def test_contrato_registro_con_huella_y_una_fila_por_escenario():
    texto = redactar(MATRIZ, [{"cumple": True, "ocurrido": "ok | bien"}] * len(MATRIZ), "hoy")
    assert f"- Huella de la matriz: {huella(MATRIZ)}" in texto
    assert all(ok for _, ok, _ in revisar(MATRIZ, texto))


def test_regenerar_conserva_las_correcciones_sin_mezclarlas_con_un_hallazgo():
    falla = [{"cumple": False, "ocurrido": "x"}]
    anterior = redactar([FILA], falla, "hoy") + "\n## Correcciones\n\n- M-09: corregido.\n"
    nuevo = redactar([FILA], falla, "mañana", anterior)
    assert nuevo.count("- M-09: corregido.") == 1
    assert "M-09" not in hallazgos_anteriores(nuevo)["M-01"]
