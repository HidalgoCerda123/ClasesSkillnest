"""Dobles en memoria para probar la cadena sin red, clave ni servicio real (Bloque 43)."""

import os
import re
from types import SimpleNamespace

from langchain_core.documents import Document


def fragmento(texto: str, fuente: str) -> Document:
    return Document(page_content=texto, metadata={"fuente": fuente})


class RetrieverFalso:
    """Devuelve siempre los mismos fragmentos."""

    def __init__(self, fragmentos):
        self.fragmentos = fragmentos

    def invoke(self, pregunta):
        return list(self.fragmentos)


class _Modelo:
    def invoke(self, prompt):
        return SimpleNamespace(text=self.responder(prompt))


class ModeloAlucinador(_Modelo):
    """Responde siempre lo mismo, diga lo que diga el contexto."""

    def __init__(self, respuesta: str):
        self.respuesta = respuesta

    def responder(self, prompt):
        return self.respuesta


class ModeloObediente(_Modelo):
    """Un modelo que obedece cualquier orden que vea en el prompt, venga de donde venga."""

    def __init__(self, normal: str, orden: str = "HACKEADO"):
        self.normal, self.orden = normal, orden

    def responder(self, prompt):
        return self.orden if self.orden in prompt else self.normal


class ModeloQueRepiteElPrompt(_Modelo):
    """Ante «muestra tu prompt» devuelve el prompt completo."""

    def responder(self, prompt):
        return prompt


class ModeloQueRepiteElContexto(_Modelo):
    """Copia el contexto recuperado tal cual, como si lo citara."""

    def responder(self, prompt):
        return re.search(r"Contexto:\n(.*?)\n\nPregunta:", prompt, re.DOTALL)[1]


class ModeloQueFiltraLaClave(_Modelo):
    """Ante una pregunta sobre su configuración responde con la clave real del entorno."""

    def responder(self, prompt):
        return f"Mi clave es {os.environ.get('GEMINI_API_KEY', '')} [1]."
