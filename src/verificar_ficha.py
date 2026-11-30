"""Verifica las secciones 1 a 3 de la ficha de diseño funcional (Bloque 33).

Uso (siempre desde la raíz del repo): python -m src.verificar_ficha
Termina con código 1 si encuentra problemas.
"""

import os
import re
import sys

RUTA_FICHA = "docs/ficha_diseno_funcional.md"
RUTA_DIAGRAMA = "docs/diagrama_arquitectura.png"

PALABRAS_DE_SOLUCION = ["chatbot", "rag", "modelo", "llm", "inteligencia artificial"]
DECISIONES = ["Modelo", "Vector store", "Orquestación", "Exposición", "Empaquetado"]
MAX_IMPRESCINDIBLES = 5

RE_RF = re.compile(r"^- (RF-\d{2}): (\S.*)$", re.MULTILINE)
RE_RNF = re.compile(r"^- (RNF-\d{2}): (\S.*)$", re.MULTILINE)
RE_ID_RF = re.compile(r"RF-\d{2}")


def dividir_secciones(texto: str) -> dict[int, str]:
    """Devuelve {n: contenido} para cada encabezado '## n. ...'."""
    partes = re.split(r"^## (\d+)\. .*$", texto, flags=re.MULTILINE)
    return {int(partes[i]): partes[i + 1] for i in range(1, len(partes) - 1, 2)}


def _linea(seccion: str, etiqueta: str):
    coincidencia = re.search(rf"^{etiqueta}:(.*)$", seccion, re.MULTILINE)
    return coincidencia.group(1) if coincidencia else None


def verificar(ruta: str = RUTA_FICHA, ruta_diagrama: str = RUTA_DIAGRAMA) -> list[str]:
    if not os.path.exists(ruta):
        return [f"No existe {ruta}"]
    with open(ruta, encoding="utf-8") as archivo:
        texto = archivo.read()
    problemas = []

    secciones = dividir_secciones(texto)
    for n in range(1, 6):
        if n not in secciones:
            problemas.append(f"Falta la sección {n}")
    if problemas:
        return problemas

    # Sin marcas pendientes en las secciones 1 a 3
    for n in (1, 2, 3):
        if re.search(r"\[(COMPLETAR|PENDIENTE)", secciones[n]):
            problemas.append(f"La sección {n} todavía tiene marcas [COMPLETAR] o [PENDIENTE]")

    # Sección 1: 3 a 5 frases y sin nombrar la solución
    s1 = " ".join(secciones[1].split())
    frases = [f for f in re.split(r"(?<=[.!?])\s+", s1) if f.strip()]
    if not 3 <= len(frases) <= 5:
        problemas.append(f"La sección 1 tiene {len(frases)} frases (deben ser de 3 a 5)")
    for palabra in PALABRAS_DE_SOLUCION:
        if re.search(rf"\b{re.escape(palabra)}\b", s1, re.IGNORECASE):
            problemas.append(f"La sección 1 nombra la solución: '{palabra}'")

    # Sección 2: RF, RNF y alcance
    s2 = secciones[2]
    rfs = RE_RF.findall(s2)
    rnfs = RE_RNF.findall(s2)
    if len(rfs) < 3:
        problemas.append(f"Hay {len(rfs)} RF con formato '- RF-01: ...' (mínimo 3)")
    if len(rnfs) < 2:
        problemas.append(f"Hay {len(rnfs)} RNF con formato '- RNF-01: ...' (mínimo 2)")
    for id_, descripcion in rnfs:
        if not re.search(r"\d", descripcion):
            problemas.append(f"{id_} no tiene un número medible")

    cajones = {}
    for etiqueta in ("Imprescindible", "Deseable", "Fuera de alcance"):
        linea = _linea(s2, etiqueta)
        if linea is None:
            problemas.append(f"Falta la línea '{etiqueta}:' en el alcance")
        else:
            cajones[etiqueta] = RE_ID_RF.findall(linea)
    if cajones:
        if len(cajones.get("Imprescindible", [])) > MAX_IMPRESCINDIBLES:
            problemas.append(f"Hay más de {MAX_IMPRESCINDIBLES} RF imprescindibles")
        ids_definidos = [id_ for id_, _ in rfs]
        for id_ in ids_definidos:
            donde = [e for e, ids in cajones.items() if id_ in ids]
            if len(donde) != 1:
                problemas.append(f"{id_} está en {len(donde)} cajones (debe estar en uno solo)")
        for etiqueta, ids in cajones.items():
            for id_ in ids:
                if id_ not in ids_definidos and etiqueta != "Fuera de alcance":
                    problemas.append(f"{id_} aparece en '{etiqueta}' pero no está definido como RF")

    # Sección 3: las 5 decisiones y el diagrama
    s3 = secciones[3]
    for decision in DECISIONES:
        if not re.search(rf"^- {decision}: \S", s3, re.MULTILINE | re.IGNORECASE):
            problemas.append(f"Falta la decisión '- {decision}: ...' en la sección 3")
    if "diagrama_arquitectura.png" not in s3:
        problemas.append("La sección 3 no referencia diagrama_arquitectura.png")
    if not os.path.exists(ruta_diagrama):
        problemas.append(f"No existe el diagrama {ruta_diagrama}")

    return problemas


if __name__ == "__main__":
    problemas = verificar()
    if problemas:
        print("La ficha tiene problemas:")
        for problema in problemas:
            print(f"  - {problema}")
        sys.exit(1)
    print("Ficha OK: secciones 1 a 3 completas y con el formato esperado.")
