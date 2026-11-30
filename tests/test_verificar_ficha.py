import pytest

from src import presupuesto_alcance as pa
from src.crear_ficha import crear_ficha
from src.verificar_ficha import RUTA_DIAGRAMA, RUTA_FICHA, verificar


@pytest.fixture
def ficha_real():
    with open(RUTA_FICHA, encoding="utf-8") as archivo:
        return archivo.read()


def _verificar_texto(tmp_path, texto):
    ruta = tmp_path / "ficha.md"
    ruta.write_text(texto, encoding="utf-8")
    return verificar(str(ruta), RUTA_DIAGRAMA)


def test_la_ficha_real_pasa_la_verificacion():
    assert verificar() == []


def test_detecta_la_solucion_nombrada_en_el_problema(tmp_path, ficha_real):
    texto = ficha_real.replace("El equipo de soporte", "Un chatbot para el equipo de soporte", 1)
    assert any("chatbot" in p for p in _verificar_texto(tmp_path, texto))


def test_detecta_un_rf_en_dos_cajones(tmp_path, ficha_real):
    texto = ficha_real.replace("Deseable: RF-06, RF-07", "Deseable: RF-06, RF-07, RF-01")
    assert any("RF-01 está en 2 cajones" in p for p in _verificar_texto(tmp_path, texto))


def test_detecta_mas_de_5_imprescindibles(tmp_path, ficha_real):
    texto = ficha_real.replace("RF-04, RF-05", "RF-04, RF-05, RF-06")
    assert any("más de 5" in p for p in _verificar_texto(tmp_path, texto))


def test_detecta_rnf_sin_numero(tmp_path, ficha_real):
    texto = ficha_real.replace(
        "- RNF-04: Seguridad: 0 reembolsos", "- RNF-04: Seguridad: ningún reembolso"
    ).replace("medido con las pruebas de `tests/test_agente_supervision.py`", "medido a ojo")
    assert any("RNF-04 no tiene un número" in p for p in _verificar_texto(tmp_path, texto))


def test_detecta_marcas_pendientes_en_secciones_1_a_3(tmp_path, ficha_real):
    texto = ficha_real.replace("- Empaquetado: una imagen Docker", "- Empaquetado: [COMPLETAR: una imagen Docker")
    assert any("sección 3 todavía tiene marcas" in p for p in _verificar_texto(tmp_path, texto))


def test_detecta_diagrama_inexistente(tmp_path, ficha_real):
    ruta = tmp_path / "ficha.md"
    ruta.write_text(ficha_real, encoding="utf-8")
    assert any("No existe el diagrama" in p for p in verificar(str(ruta), str(tmp_path / "no_hay.png")))


def test_crear_ficha_no_sobrescribe(tmp_path):
    ruta = str(tmp_path / "docs" / "ficha.md")
    assert crear_ficha(ruta) is True
    (tmp_path / "docs" / "ficha.md").write_text("editado a mano", encoding="utf-8")
    assert crear_ficha(ruta) is False
    assert (tmp_path / "docs" / "ficha.md").read_text(encoding="utf-8") == "editado a mano"


def test_presupuesto_incluye_por_prioridad_y_avisa_capas_sin_cubrir():
    plan = pa.planificar()
    ids = [f[0] for f in plan["incluidas"]]
    assert {"RF-01", "RF-02", "RF-03", "RF-04", "RF-05"} <= set(ids)
    assert "RF-07" not in ids and plan["usadas"] <= plan["presupuesto"]
    assert plan["capas_sin_cubrir"] == []

    sin_exposicion = [f for f in pa.FUNCIONALIDADES if f[3] != "exposicion"]
    assert "exposicion" in pa.planificar(sin_exposicion)["capas_sin_cubrir"]


def test_la_novedad_multiplica_las_horas():
    assert pa.horas_reales(4, True) == 4 * pa.FACTOR_NOVEDAD
    assert pa.horas_reales(4, False) == 4
