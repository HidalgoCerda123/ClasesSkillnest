from langchain_core.documents import Document

from src.servicio.cadena import construir_prompt


def fragmento(texto, fuente=None):
    return Document(page_content=texto, metadata={"fuente": fuente} if fuente else {})


def test_numera_los_fragmentos_desde_uno_e_incluye_la_pregunta():
    prompt, citas = construir_prompt("¿Qué es?", [fragmento("Uno.", "a.md"), fragmento("Dos.", "b.md")])
    assert "[1] Uno.\n\n[2] Dos." in prompt
    assert "Pregunta: ¿Qué es?" in prompt
    assert citas == {1: "a.md", 2: "b.md"}


def test_limite_fragmento_sin_fuente_se_marca_desconocida():
    assert construir_prompt("x", [fragmento("Texto.")])[1] == {1: "desconocida"}


def test_contrato_texto_y_mapa_de_citas_incluso_sin_fragmentos():
    for fragmentos in ([fragmento("Uno.", "a.md")], []):
        prompt, citas = construir_prompt("pregunta", fragmentos)
        assert isinstance(prompt, str) and "SOLO el contexto" in prompt
        assert "{contexto}" not in prompt and "{pregunta}" not in prompt
        assert list(citas) == list(range(1, len(fragmentos) + 1))
        assert all(isinstance(fuente, str) for fuente in citas.values())
