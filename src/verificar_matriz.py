"""Comprueba 6 reglas sobre la matriz y su registro; no necesita Docker (Bloque 42).

Uso (desde la raíz del repo): python -m src.verificar_matriz
Termina con código 0 solo si las 6 se cumplen.
"""

import re
import sys

from src.ejecutar_matriz import PENDIENTE, REGISTRO, hallazgos_anteriores, huella
from src.matriz_pruebas import MATRIZ

CAMPOS = ("id", "tipo", "escenario", "peticion", "esperado", "cubre")
TIPOS = {"válido", "inválido", "borde"}
IMPRESCINDIBLES = {"RF-01", "RF-02", "RF-03", "RF-04", "RF-05"}
CAUSAS = {"defecto", "expectativa", "limitación", "entorno"}


def explicado(texto: str) -> bool:
    causa = re.search(r"^- Causa: (\w+)", texto, re.MULTILINE)
    decision = re.search(r"^- Decisión: (.+)$", texto, re.MULTILINE)
    return (bool(causa) and causa[1].lower() in CAUSAS and bool(decision)
            and PENDIENTE not in texto)


def revisar(matriz: list[dict], registro: str) -> list[tuple[str, bool, str]]:
    completas = [f for f in matriz if all(f.get(c) for c in CAMPOS)]
    ids = [f.get("id") for f in matriz]
    tipos = {f.get("tipo") for f in matriz}
    cubiertos = {rf for f in matriz for rf in f.get("cubre", [])}
    en_registro = dict(re.findall(r"^\| (M-\d+) \|.*\| (CUMPLE|FALLA) \|$", registro, re.MULTILINE))
    hallazgos = hallazgos_anteriores(registro)
    sin_explicar = [id for id, r in en_registro.items() if r == "FALLA" and not explicado(hallazgos.get(id, ""))]
    return [
        ("MAT-1 4 escenarios o más, completos y sin ids repetidos",
         len(matriz) >= 4 and len(completas) == len(matriz) and len(set(ids)) == len(ids),
         f"{len(completas)} completos de {len(matriz)}"),
        ("MAT-2 hay válidos, inválidos y de borde", tipos == TIPOS, ", ".join(sorted(map(str, tipos)))),
        ("MAT-3 cubre los requisitos imprescindibles", IMPRESCINDIBLES <= cubiertos,
         f"faltan {sorted(IMPRESCINDIBLES - cubiertos)}" if IMPRESCINDIBLES - cubiertos else "RF-01 a RF-05"),
        ("MAT-4 el registro corresponde a esta matriz", f"- Huella de la matriz: {huella(matriz)}" in registro,
         f"huella actual {huella(matriz)}"),
        ("MAT-5 el registro tiene todos los escenarios", set(en_registro) == set(ids),
         f"{len(en_registro)} de {len(ids)}"),
        ("MAT-6 cada falla tiene causa y decisión", bool(en_registro) and not sin_explicar,
         f"sin explicar: {', '.join(sin_explicar)}" if sin_explicar
         else f"{list(en_registro.values()).count('FALLA')} fallas explicadas"),
    ]


if __name__ == "__main__":
    registro = REGISTRO.read_text(encoding="utf-8") if REGISTRO.is_file() else ""
    resultados = revisar(MATRIZ, registro)
    for nombre, ok, evidencia in resultados:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {evidencia}")
    correctas = sum(ok for _, ok, _ in resultados)
    print(f"\n{correctas} de {len(resultados)} reglas cumplidas")
    sys.exit(0 if correctas == len(resultados) else 1)
