from types import SimpleNamespace

from src.servicio.cadena import generar


class ModeloFalso:
    def __init__(self, texto):
        self.texto, self.prompts = texto, []

    def invoke(self, prompt):
        self.prompts.append(prompt)
        return SimpleNamespace(text=self.texto, content=[{"type": "text", "text": self.texto}])


def test_envia_el_prompt_tal_cual_y_devuelve_el_texto():
    modelo = ModeloFalso("Hasta 3 veces [1].")
    assert generar(modelo, "PROMPT") == "Hasta 3 veces [1]."
    assert modelo.prompts == ["PROMPT"]


def test_limite_respuesta_en_blanco_queda_vacia():
    assert generar(ModeloFalso("  \n "), "PROMPT") == ""


def test_contrato_siempre_texto_sin_espacios_sobrantes():
    for texto in ("respuesta\n", ""):
        salida = generar(ModeloFalso(texto), "PROMPT")
        assert isinstance(salida, str) and salida == salida.strip()
