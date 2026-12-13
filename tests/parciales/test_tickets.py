from src.servicio.esquemas import EstadoTicket
from src.servicio.logica import estado_ticket


def test_estado_y_historial_de_t1001():
    assert estado_ticket("T-1001", incluir_historial=True) == {
        "numero_ticket": "T-1001",
        "estado": "en revisión por el equipo técnico",
        "historial": ["creado", "asignado a soporte técnico", "en revisión"],
    }


def test_limite_minusculas_y_espacios():
    assert estado_ticket("  t-1001 ")["numero_ticket"] == "T-1001"


def test_limite_ticket_inexistente_o_vacio_es_none():
    assert estado_ticket("T-9999") is None
    assert estado_ticket("") is None


def test_contrato_con_y_sin_historial():
    for incluir in (True, False):
        salida = estado_ticket("T-1002", incluir)
        assert set(salida) == {"numero_ticket", "estado", "historial"}
        assert (isinstance(salida["historial"], list)) is incluir
        EstadoTicket(**salida)


def test_contrato_modificar_la_salida_no_altera_los_datos():
    estado_ticket("T-1001", True)["historial"].clear()
    assert estado_ticket("T-1001", True)["historial"]
