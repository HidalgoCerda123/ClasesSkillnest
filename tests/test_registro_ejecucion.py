import pytest

from src.registrar_ejecucion import documento, zona_automatica
from src.verificar_registro import revisar

HECHOS = [("Huella del código", "abc"), ("Componentes de respaldo", "ninguno"),
          ("Pruebas (pytest)", "10 passed"), ("Escenarios cumplidos", "15 de 15"),
          ("Dos corridas iguales", "sí")]
TEXTO = documento(zona_automatica(HECHOS), "").replace(
    "[COMPLETAR]", "Una observación suficientemente larga para contar como escrita.")


def fallan(texto, huella="abc"):
    return [nombre[:5] for nombre, ok, _ in revisar(texto, huella) if not ok]


def test_un_registro_completo_cumple_las_seis():
    assert len(revisar(TEXTO, "abc")) == 6 and fallan(TEXTO) == []


def test_regenerar_conserva_lo_escrito_a_mano():
    assert "suficientemente larga" in documento(zona_automatica(HECHOS), TEXTO)


@pytest.mark.parametrize("viejo,nuevo,esperado", [
    ("15 de 15", "14 de 15", ["REG-1", "REG-4"]),
    ("Una observación suficientemente larga para contar como escrita.", "[COMPLETAR]", ["REG-2"]),
])
def test_detecta_ediciones_y_secciones_vacias(viejo, nuevo, esperado):
    assert fallan(TEXTO.replace(viejo, nuevo, 1)) == esperado


def test_codigo_cambiado_y_respaldo_sin_declarar():
    assert fallan(TEXTO, huella="otra") == ["REG-3"]
    con = documento(zona_automatica([(n, "modelo simulado" if "respaldo" in n else v) for n, v in HECHOS]), TEXTO)
    assert fallan(con) == ["REG-5"]
