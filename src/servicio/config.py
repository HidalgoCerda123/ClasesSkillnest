"""Configuración del servicio: todo llega por variables de entorno (Bloque 38).

GEMINI_API_KEY es un secreto y no tiene valor por omisión. ENTORNO es
configuración y sí lo tiene. En local se leen también del archivo .env.
"""

import os

from dotenv import load_dotenv


class ClaveNoConfigurada(RuntimeError):
    """Falta GEMINI_API_KEY: no se puede usar el modelo."""


def entorno() -> str:
    load_dotenv()
    return os.getenv("ENTORNO") or "desarrollo"


def clave_gemini() -> str:
    load_dotenv()
    return os.getenv("GEMINI_API_KEY", "").strip()


def exigir_clave() -> str:
    clave = clave_gemini()
    if not clave:
        raise ClaveNoConfigurada("Falta GEMINI_API_KEY en el entorno del servicio.")
    return clave
