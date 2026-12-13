from src.servicio.cadena import empaquetar
from src.servicio.esquemas import Respuesta

CITAS = {1: "a.md", 2: "b.md", 3: "a.md"}


def test_solo_las_fuentes_citadas_en_orden_y_sin_repetir():
    assert empaquetar("Dato [2]. Otro [1] y [3].", CITAS) == {
        "respuesta": "Dato [2]. Otro [1] y [3].", "fuentes": ["b.md", "a.md"]}


def test_limite_cita_agrupada_cuenta_cada_numero():
    assert empaquetar("Ambos [1, 2].", CITAS)["fuentes"] == ["a.md", "b.md"]


def test_limite_cita_inventada_no_agrega_fuente():
    assert empaquetar("Falso [9].", CITAS)["fuentes"] == []


def test_contrato_cumple_el_esquema_de_la_api():
    for texto, citas in (("Con cita [1].", CITAS), ("Sin cita.", CITAS), ("", {})):
        salida = empaquetar(texto, citas)
        assert set(salida) == {"respuesta", "fuentes"}
        assert isinstance(salida["respuesta"], str) and isinstance(salida["fuentes"], list)
        Respuesta(**salida)
