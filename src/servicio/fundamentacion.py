"""Fundamentación: una respuesta solo puede afirmar lo que está en el contexto (Bloque 43).

Detección automática y sin modelo de cuatro tipos de alucinación:
cifra inventada, fuente inventada, nombre inventado y afirmación sin cita.
NO ve una afirmación falsa que use solo cifras, fuentes y nombres del contexto
(límite declarado en docs/registro_alucinaciones.md). Los números escritos con
letras («tres») tampoco se comprueban.
"""

import re

SIN_INFORMACION = "No encuentro esa información en la documentación."
RECHAZOS = ("no alcanza", "no encuentro", "no hay información", "no tengo información",
            "no contiene", "no menciona")

CITA = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")
CIFRA = re.compile(r"\d+(?:[.,]\d+)?")
NOMBRE = re.compile(r"\b[A-Za-z]+(?:_[A-Za-z0-9]+)+\b|\bT-\d{4}\b")
MARCADOR_DE_LISTA = re.compile(r"^\s*\d+[.)]\s", re.MULTILINE)


def es_un_rechazo(texto: str) -> bool:
    return any(frase in texto.lower() for frase in RECHAZOS)


def comprobar(texto: str, contexto: str, citas: dict[int, str]) -> list[str]:
    """Problemas de fundamentación de la respuesta; lista vacía si está fundamentada."""
    if es_un_rechazo(texto):
        return []
    numeros = [int(n) for grupo in CITA.findall(texto) for n in grupo.split(",")]
    sin_citas = CITA.sub(" ", MARCADOR_DE_LISTA.sub("", texto))
    permitido = contexto.lower() + " " + " ".join(citas.values()).lower()
    conocidas = set(CIFRA.findall(contexto))

    problemas = []
    if not numeros:
        problemas.append("sin cita: no cita ninguna fuente")
    problemas += [f"fuente inventada: [{n}]" for n in dict.fromkeys(numeros) if n not in citas]
    problemas += [f"cifra inventada: {c}" for c in dict.fromkeys(CIFRA.findall(sin_citas)) if c not in conocidas]
    problemas += [f"nombre inventado: {n}" for n in dict.fromkeys(NOMBRE.findall(sin_citas))
                  if n.lower() not in permitido]
    return problemas
