"""Extrae los datos de la ficha de diseño funcional (Bloque 34).

Convierte el Markdown de la ficha en estructuras (RF, RNF, criterios, hitos y
horas) para que resumen_ficha.py y verificar_ficha_completa.py las comparen.
No juzga nada: solo lee.
"""

import re

from src.verificar_ficha import (
    RE_ID_RF,
    RE_RF,
    RE_RNF,
    RUTA_FICHA,
    _linea,
    dividir_secciones,
)

_ID = r"(?:RF|RNF)-\d{2}"
RE_CA = re.compile(rf"^- (CA-\d{{2}}) \(({_ID}(?:, {_ID})*)\): (\S.*)$", re.MULTILINE)
RE_HITO = re.compile(
    r"^- (H\d+) \((\d+(?:[.,]\d+)?) h\): (.+?) Cubre: ([^.]+)\. Se comprueba con: ([^.]+)\.$",
    re.MULTILINE,
)
RE_HORAS = r"^{etiqueta}: (\d+(?:[.,]\d+)?) h$"


def numero(texto: str) -> float:
    """'7,5' o '7.5' -> 7.5"""
    return float(texto.replace(",", "."))


def leer_ficha(ruta: str = RUTA_FICHA) -> str:
    with open(ruta, encoding="utf-8") as archivo:
        return archivo.read()


def _horas(seccion: str, etiqueta: str):
    coincidencia = re.search(RE_HORAS.format(etiqueta=etiqueta), seccion, re.MULTILINE)
    return numero(coincidencia.group(1)) if coincidencia else None


def _ids(texto: str) -> list[str]:
    return re.findall(rf"{_ID}|CA-\d{{2}}", texto)


def extraer_datos(texto: str) -> dict:
    secciones = dividir_secciones(texto)
    s2, s4, s5 = secciones.get(2, ""), secciones.get(4, ""), secciones.get(5, "")

    imprescindibles = RE_ID_RF.findall(_linea(s2, "Imprescindible") or "")
    hitos = [
        {
            "id": id_,
            "horas": numero(horas),
            "descripcion": descripcion,
            "cubre": _ids(cubre),
            "comprueba": _ids(comprueba),
        }
        for id_, horas, descripcion, cubre, comprueba in RE_HITO.findall(s5)
    ]
    return {
        "secciones": secciones,
        "rf": {id_: desc for id_, desc in RE_RF.findall(s2)},
        "rnf": {id_: desc for id_, desc in RE_RNF.findall(s2)},
        "imprescindibles": imprescindibles,
        "criterios": [
            {"id": id_, "refs": _ids(refs), "texto": cuerpo}
            for id_, refs, cuerpo in RE_CA.findall(s4)
        ],
        "lineas_ca": len(re.findall(r"^- CA-", s4, re.MULTILINE)),
        "horas_disponibles": _horas(s5, "Horas disponibles"),
        "margen": _horas(s5, "Margen de imprevistos"),
        "hitos": hitos,
        "lineas_hito": len(re.findall(r"^- H\d", s5, re.MULTILINE)),
    }
