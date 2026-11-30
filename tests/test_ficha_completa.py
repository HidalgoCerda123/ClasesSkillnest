import pytest

from src.ficha_datos import extraer_datos, leer_ficha, numero
from src.resumen_ficha import analizar
from src.verificar_ficha_completa import (
    verificar_pendientes_4_y_5,
    verificar_por_capas,
    verificar_revision,
)


@pytest.fixture
def texto():
    return leer_ficha()


def _problemas(texto):
    return analizar(extraer_datos(texto))


def test_todas_las_capas_de_la_ficha_real_pasan():
    for nombre, problemas in verificar_por_capas():
        assert problemas == [], nombre


def test_extrae_criterios_hitos_y_horas(texto):
    datos = extraer_datos(texto)
    assert len(datos["criterios"]) == 13 and len(datos["hitos"]) == 6
    assert datos["horas_disponibles"] == 50 and datos["margen"] == 4
    assert datos["hitos"][4]["horas"] == 7.5
    assert datos["hitos"][0]["cubre"] == ["RF-01", "RNF-03"]
    assert numero("7,5") == 7.5


def test_detecta_imprescindible_sin_criterio(texto):
    sin_rf05 = "\n".join(l for l in texto.splitlines() if not l.startswith(("- CA-08", "- CA-09")))
    problemas = _problemas(sin_rf05)
    assert any("RF-05 es imprescindible y no tiene ningún criterio" in p for p in problemas)


def test_detecta_rnf_sin_criterio(texto):
    sin_rnf04 = "\n".join(l for l in texto.splitlines() if not l.startswith("- CA-13"))
    assert any("RNF-04 no tiene ningún criterio" in p for p in _problemas(sin_rnf04))


def test_detecta_falta_de_caso_negativo(texto):
    assert any("caso negativo" in p for p in _problemas(texto.replace("Caso negativo: ", "")))


def test_detecta_criterio_suelto(texto):
    con_suelto = texto.replace("## 5. Plan", "- CA-14 (RF-01): Un criterio que ningún hito usa.\n\n## 5. Plan")
    assert any("CA-14 está suelto" in p for p in _problemas(con_suelto))


def test_detecta_horas_sobre_el_tope(texto):
    assert any("superan el tope" in p for p in _problemas(texto.replace("(13 h)", "(20 h)")))


def test_detecta_construccion_distinta_de_presupuesto(texto):
    assert any("no coinciden con presupuesto_alcance" in p for p in _problemas(texto.replace("(4 h): Clasificación", "(3 h): Clasificación")))


def test_detecta_hito_mal_formado(texto):
    roto = texto.replace(" Se comprueba con: CA-11.", "")
    assert any("no tienen el formato" in p for p in _problemas(roto))


def test_detecta_marcas_pendientes_en_4_y_5(texto):
    datos = extraer_datos(texto.replace("- H1 (4 h)", "[PENDIENTE: hitos]\n- H1 (4 h)"))
    assert any("sección 5" in p for p in verificar_pendientes_4_y_5(datos))


REVISION_OK = """# Revisión del alcance
Revisor: Ana Pérez (par del programa)
Fecha: 2026-11-29
- Hallazgo 1 (criterio 4): texto
  Decisión: aceptado — se cambia algo
- Hallazgo 2: otro texto
  Decisión: rechazado — motivo
- Acierto: algo bien hecho
"""


def _revision(tmp_path, contenido):
    ruta = tmp_path / "revision.md"
    ruta.write_text(contenido, encoding="utf-8")
    return verificar_revision(str(ruta))


def test_revision_valida(tmp_path):
    assert _revision(tmp_path, REVISION_OK) == []


def test_revision_exige_decision_con_sangria_y_valor_valido(tmp_path):
    sin_sangria = REVISION_OK.replace("  Decisión: aceptado", "Decisión: aceptado")
    assert any("Decisión" in p for p in _revision(tmp_path, sin_sangria))
    invalida = REVISION_OK.replace("aceptado", "quizás")
    assert any("Decisión" in p for p in _revision(tmp_path, invalida))


def test_revision_exige_dos_hallazgos_fecha_valida_y_acierto(tmp_path):
    un_hallazgo = REVISION_OK.replace("- Hallazgo 2: otro texto\n  Decisión: rechazado — motivo\n", "")
    assert any("mínimo 2" in p for p in _revision(tmp_path, un_hallazgo))
    assert any("no es válida" in p for p in _revision(tmp_path, REVISION_OK.replace("2026-11-29", "2026-13-45")))
    assert any("Acierto" in p for p in _revision(tmp_path, REVISION_OK.replace("- Acierto:", "- Otro:")))


def test_revision_acepta_autorrevision_y_rechaza_revisor_sin_tipo(tmp_path):
    assert _revision(tmp_path, REVISION_OK.replace("(par del programa)", "(autorrevisión)")) == []
    assert any("Revisor" in p for p in _revision(tmp_path, REVISION_OK.replace(" (par del programa)", "")))


def test_revision_inexistente(tmp_path):
    assert verificar_revision(str(tmp_path / "no_existe.md")) == [f"No existe {tmp_path / 'no_existe.md'}"]
