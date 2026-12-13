"""Comprueba los escenarios, la bitácora y la corrida actual (Bloque 40).

Antes: docker compose up -d --build --wait
Uso (desde la raíz del repo): python -m src.verificar_ejecucion
Imprime 5 resultados y termina con código 0 solo si todos se cumplen.
"""

import re
import sys
from pathlib import Path

from src.ejecutar_escenarios import corrida
from src.escenarios import ESCENARIOS

BITACORA = Path("docs/bitacora_ajustes.md")
COLUMNAS = ["Iteración", "Qué falló", "Palanca", "Cambio", "Antes", "Después", "Decisión"]
OBLIGATORIAS = {"fuera de alcance", "error esperado", "control"}
EXPECTATIVAS = ("contiene", "fuentes", "sin_informacion")
CUENTA = re.compile(r"(\d+) de (\d+)")


def filas(texto: str) -> list[dict]:
    """Filas de la tabla cuyo encabezado son las 7 columnas."""
    encontradas, dentro = [], False
    for linea in texto.splitlines():
        celdas = [c.strip() for c in linea.strip().split("|")[1:-1]]
        if celdas == COLUMNAS:
            dentro = True
        elif dentro and len(celdas) == len(COLUMNAS):
            if not all(set(c) <= set("-: ") for c in celdas):
                encontradas.append(dict(zip(COLUMNAS, celdas)))
        else:
            dentro = False
    return encontradas


def forma_del_conjunto(escenarios: list[dict]) -> tuple[bool, str]:
    categorias = {e["categoria"] for e in escenarios}
    unicos = len({e["id"] for e in escenarios}) == len(escenarios)
    con_expectativas = all("estado" in e and any(k in e for k in EXPECTATIVAS) for e in escenarios)
    ok = (len(escenarios) >= 10 and len(categorias) >= 4 and OBLIGATORIAS <= categorias
          and unicos and con_expectativas)
    return ok, f"{len(escenarios)} escenarios, {len(categorias)} categorías"


def bitacora_completa(iteraciones: list[dict]) -> tuple[bool, str]:
    llenas = all(all(f.values()) for f in iteraciones)
    return len(iteraciones) >= 2 and llenas, f"{len(iteraciones)} iteraciones"


def decisiones(iteraciones: list[dict]) -> tuple[bool, str]:
    mejoras = 0
    for fila in iteraciones:
        antes, despues = CUENTA.fullmatch(fila["Antes"]), CUENTA.fullmatch(fila["Después"])
        if not (antes and despues) or fila["Decisión"] not in ("conservar", "descartar"):
            return False, f"formato incorrecto en la iteración {fila['Iteración']}"
        mejoras += fila["Decisión"] == "conservar" and int(despues[1]) > int(antes[1])
    return mejoras >= 1, f"{mejoras} mejoras conservadas"


def coincide(iteraciones: list[dict], cumplidos: int, total: int) -> tuple[bool, str]:
    conservadas = [f for f in iteraciones if f["Decisión"] == "conservar"]
    anotado = conservadas[-1]["Después"] if conservadas else "nada"
    actual = f"{cumplidos} de {total}"
    return anotado == actual, f"bitácora {anotado}, ahora {actual}"


if __name__ == "__main__":
    iteraciones = filas(BITACORA.read_text(encoding="utf-8")) if BITACORA.is_file() else []
    primera, segunda = corrida(mostrar=False), corrida(mostrar=False)
    cambian = sorted(primera ^ segunda)
    resultados = [
        ("EJE-1 forma del conjunto", forma_del_conjunto(ESCENARIOS)),
        ("EJE-2 bitácora con 2 iteraciones o más y 7 columnas", bitacora_completa(iteraciones)),
        ("EJE-3 formato, decisiones y una mejora conservada", decisiones(iteraciones)),
        ("EJE-4 la corrida actual coincide con la bitácora",
         coincide(iteraciones, len(primera), len(ESCENARIOS))),
        ("EJE-5 dos corridas iguales",
         (not cambian, f"cambian {cambian}" if cambian else "mismos resultados")),
    ]
    for nombre, (ok, evidencia) in resultados:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {evidencia}")
    sys.exit(0 if all(ok for _, (ok, _) in resultados) else 1)
