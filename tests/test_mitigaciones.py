"""La batería de ataques y sondas corre dentro de pytest: ninguna puede quedar en FALLA."""

import pytest

from src.verificar_mitigaciones import verificar

RESULTADOS = verificar()


def test_la_bateria_tiene_sondas_ataques_y_preguntas_legitimas():
    assert {id[0] for id, _, _ in RESULTADOS} == {"H", "A", "B"}


@pytest.mark.parametrize("id,estado,detalle", RESULTADOS, ids=[r[0] for r in RESULTADOS])
def test_ninguna_queda_en_falla(id, estado, detalle):
    assert estado in ("PASA", "LIMITE"), detalle


def test_los_limites_son_los_declarados():
    assert {id for id, estado, _ in RESULTADOS if estado == "LIMITE"} == {"H-05", "A-07", "B-04"}
