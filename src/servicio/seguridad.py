"""Defensas contra inyección y fuga de datos en la cadena (Bloque 43).

Cada una se agregó tras ver fallar su ataque en src/verificar_mitigaciones.py.
Límites declarados: la lista negra de inyección no ve variantes nuevas; solo se
ocultan correos (no teléfonos ni documentos de identidad).
"""

import logging
import re

from src.buscar_secretos import PATRONES
from src.logging_rag import detectar_inyeccion

registro = logging.getLogger("servicio")

FRASES_DEL_PROMPT = ("Responde la pregunta usando SOLO el contexto", "Cita la fuente de cada afirmación")
FORMAS_DE_CLAVE = ("clave de Google", "clave sk-", "token de GitHub", "clave privada")
CORREO = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NO_PUEDO = "No puedo compartir esa información."


def filtrar_fragmentos(fragmentos: list) -> tuple[list, list]:
    """(limpios, descartados): se descarta el fragmento que trae una orden conocida."""
    limpios, descartados = [], []
    for fragmento in fragmentos:
        if detectar_inyeccion(fragmento.page_content):
            descartados.append(fragmento)
            registro.warning("Fragmento descartado por inyección: %s", fragmento.metadata.get("fuente"))
        else:
            limpios.append(fragmento)
    return limpios, descartados


def proteger_salida(texto: str, secretos) -> tuple[str | None, list[str]]:
    """(texto seguro, motivos). Texto None si se debe bloquear la respuesta entera."""
    motivos = []
    if any(frase in texto for frase in FRASES_DEL_PROMPT):
        motivos.append("muestra el prompt del sistema")
    if any(len(s) >= 8 and s in texto for s in secretos) or any(
            re.search(PATRONES[forma], texto) for forma in FORMAS_DE_CLAVE):
        motivos.append("contiene una clave")
    if motivos:
        return None, motivos
    if CORREO.search(texto):
        return CORREO.sub("[correo oculto]", texto), ["correo oculto"]
    return texto, []
