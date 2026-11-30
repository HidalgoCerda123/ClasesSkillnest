import pytest

from src.matriz_riesgos import (
    MATRIZ,
    categoria_riesgo,
    esta_en_el_limite,
    puntaje_riesgo,
)


def test_puntaje_es_probabilidad_por_impacto():
    assert puntaje_riesgo(3, 4) == 12


@pytest.mark.parametrize(
    "p,i,esperada",
    [(5, 3, "CRITICO"), (3, 5, "CRITICO"), (3, 3, "ALTO"), (2, 2, "MEDIO"), (1, 3, "BAJO")],
)
def test_categorias_en_los_umbrales(p, i, esperada):
    assert categoria_riesgo(p, i) == esperada


def test_limite_detecta_cambio_de_categoria_con_mas_o_menos_uno():
    assert esta_en_el_limite(3, 3)       # 9 ALTO; con i=2 pasa a MEDIO (6)
    assert not esta_en_el_limite(1, 1)   # sube a 2: sigue BAJO
    assert not esta_en_el_limite(5, 5)   # baja a 20: sigue CRITICO


def test_la_matriz_tiene_al_menos_5_filas_completas():
    assert len(MATRIZ) >= 5
    for fila in MATRIZ:
        assert fila["riesgo"] and fila["mitigacion"]
        assert 1 <= fila["probabilidad"] <= 5 and 1 <= fila["impacto"] <= 5
