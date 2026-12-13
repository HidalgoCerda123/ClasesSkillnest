import pytest

from src.servicio import config


def test_entorno_por_omision_y_definido(monkeypatch):
    assert config.entorno() == "desarrollo"
    monkeypatch.setenv("ENTORNO", "pruebas")
    assert config.entorno() == "pruebas"


def test_limite_clave_vacia_o_en_blanco_cuenta_como_ausente(monkeypatch):
    for valor in ("", "   "):
        monkeypatch.setenv("GEMINI_API_KEY", valor)
        assert config.clave_gemini() == ""


def test_limite_pedir_la_clave_sin_tenerla_falla_nombrandola():
    with pytest.raises(config.ClaveNoConfigurada, match="GEMINI_API_KEY"):
        config.exigir_clave()


def test_contrato_texto_con_y_sin_clave(monkeypatch):
    assert config.clave_gemini() == ""
    monkeypatch.setenv("GEMINI_API_KEY", " clave-falsa ")
    assert config.clave_gemini() == "clave-falsa"
    assert config.exigir_clave() == "clave-falsa"
    assert isinstance(config.entorno(), str) and config.entorno()
