import pytest

from src.servicio.esquemas import CalculoReembolso
from src.servicio.logica import calcular_reembolso


def test_ochenta_por_ciento_a_los_veinte_dias():
    assert calcular_reembolso(50000, 20) == {
        "corresponde": True, "porcentaje": 80, "monto": 40000.0,
        "mensaje": "Corresponde un reembolso del 80%: $40000."}


@pytest.mark.parametrize("dias,porcentaje", [(0, 100), (10, 100), (11, 80), (30, 80), (31, 0)])
def test_limite_bordes_de_los_tramos(dias, porcentaje):
    assert calcular_reembolso(1000, dias)["porcentaje"] == porcentaje


def test_contrato_campos_y_tipos_corresponda_o_no():
    for precio, dias in ((50000, 5), (50000, 45), (0, 5)):
        salida = calcular_reembolso(precio, dias)
        assert set(salida) == {"corresponde", "porcentaje", "monto", "mensaje"}
        assert isinstance(salida["corresponde"], bool) and isinstance(salida["porcentaje"], int)
        assert isinstance(salida["monto"], float) and 0 <= salida["monto"] <= precio
        CalculoReembolso(**salida)
