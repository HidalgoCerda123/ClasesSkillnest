"""Comprueba 6 reglas de la matriz de riesgos y ejecuta la evidencia de cada riesgo (Bloque 43).

Uso (desde la raíz del repo):
    python -m src.verificar_riesgos [--escribir]   # --escribir regenera docs/matriz_riesgos.md
Termina con código 0 solo si las 6 reglas se cumplen.
"""

import subprocess
import sys
from datetime import datetime
from pathlib import Path

from src.riesgos import RIESGOS, huella, ordenados, puntaje_residual, redactar
from src.matriz_riesgos import puntaje_riesgo

MATRIZ = Path("docs/matriz_riesgos.md")
ALUCINACIONES = Path("docs/registro_alucinaciones.md")
CAMPOS = ("id", "riesgo", "probabilidad", "impacto", "mitigacion", "evidencia", "estado", "residual")
ESTADOS = {"mitigado", "parcial", "abierto"}


def ejecutar(comando: list[str]) -> bool:
    argumentos = ([sys.executable, "-m", "pytest", "-q", "-p", "no:warnings", *comando[1:]]
                  if comando[0] == "pytest" else [sys.executable, *comando[1:]])
    return subprocess.run(argumentos, capture_output=True).returncode == 0


def ejecutar_evidencia(riesgos: list[dict]) -> dict[str, bool]:
    return {r["id"]: all(ejecutar(c) for c in r["evidencia"]) for r in riesgos}


def fundamentacion_activa() -> bool:
    from src.servicio.cadena import empaquetar
    from src.servicio.fundamentacion import SIN_INFORMACION
    salida = empaquetar("Hasta 9 veces [1].", {1: "r.md"}, contexto="Hasta 3 veces.")
    return salida == {"respuesta": SIN_INFORMACION, "fuentes": []}


def revisar(riesgos: list[dict], resultados: dict[str, bool], registro: str) -> list[tuple[str, bool, str]]:
    ids = [r.get("id") for r in riesgos]
    completos = [r for r in riesgos if all(r.get(c) not in (None, "", []) for c in CAMPOS)]
    puntajes_ok = all(1 <= r["probabilidad"] <= 5 and 1 <= r["impacto"] <= 5
                      and all(1 <= v <= 5 for v in r["residual"])
                      and puntaje_residual(r) <= puntaje_riesgo(r["probabilidad"], r["impacto"])
                      for r in completos)
    sin_limitacion = [r["id"] for r in riesgos if r.get("estado") != "mitigado"
                      and not (r.get("limitacion") or {}).get("nombre") or r.get("estado") != "mitigado"
                      and not (r.get("limitacion") or {}).get("decision")]
    fallan = [id for id, ok in resultados.items() if not ok]
    en_orden = [f"| {r['id']} |" for r in ordenados(riesgos)]
    posiciones = [registro.find(marca) for marca in en_orden]
    vigente = (f"- Huella de la matriz: {huella(riesgos)}" in registro and min(posiciones, default=-1) >= 0
               and posiciones == sorted(posiciones) and ALUCINACIONES.is_file() and fundamentacion_activa())
    return [
        ("RIE-1 6 riesgos o más, completos y con ids únicos",
         len(riesgos) >= 6 and len(completos) == len(riesgos) and len(set(ids)) == len(ids),
         f"{len(completos)} completos de {len(riesgos)}"),
        ("RIE-2 probabilidad e impacto válidos y residual no mayor que el inicial", puntajes_ok, "1 a 5"),
        ("RIE-3 estado válido en todos", all(r.get("estado") in ESTADOS for r in riesgos),
         ", ".join(sorted({str(r.get('estado')) for r in riesgos}))),
        ("RIE-4 lo parcial o abierto lleva limitación y decisión", not sin_limitacion,
         f"faltan: {', '.join(sin_limitacion)}" if sin_limitacion else "todas declaradas"),
        ("RIE-5 la evidencia de cada riesgo se ejecuta y pasa", bool(resultados) and not fallan,
         f"fallan: {', '.join(fallan)}" if fallan else f"{len(resultados)} riesgos con evidencia correcta"),
        ("RIE-6 registro vigente, ordenado, con registro de alucinaciones y fundamentación activa", vigente,
         "docs/matriz_riesgos.md y docs/registro_alucinaciones.md"),
    ]


if __name__ == "__main__":
    resultados = ejecutar_evidencia(RIESGOS)
    if "--escribir" in sys.argv:
        MATRIZ.write_text(redactar(resultados, f"{datetime.now():%Y-%m-%d %H:%M}"), encoding="utf-8")
    informe = revisar(RIESGOS, resultados, MATRIZ.read_text(encoding="utf-8") if MATRIZ.is_file() else "")
    for nombre, ok, evidencia in informe:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {evidencia}")
    correctas = sum(ok for _, ok, _ in informe)
    print(f"\n{correctas} de {len(informe)} reglas cumplidas")
    sys.exit(0 if correctas == len(informe) else 1)
