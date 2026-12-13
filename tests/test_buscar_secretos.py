import pytest

from src.buscar_secretos import buscar

# Claves falsas, armadas en partes para que el propio buscador no marque este archivo.
FALSA_GOOGLE = "AI" + "za" + "0" * 35


@pytest.mark.parametrize("texto", [
    f"clave = '{FALSA_GOOGLE}'",
    "GEMINI_API_KEY=" + "x" * 30,
])
def test_detecta_claves(texto):
    assert buscar(texto)


@pytest.mark.parametrize("texto", [
    "GEMINI_API_KEY=",
    "API_KEY=tu_llave_aqui",
    'API_KEY = os.getenv("GEMINI_API_KEY")',
    "GEMINI_API_KEY: ${GEMINI_API_KEY:-}",
])
def test_no_marca_referencias_ni_ejemplos(texto):
    assert buscar(texto) == []


def test_detecta_el_valor_real_aunque_no_tenga_forma_de_clave():
    assert buscar("pegado: valor-muy-propio-123", ["valor-muy-propio-123"]) == ["un valor de tu .env"]
