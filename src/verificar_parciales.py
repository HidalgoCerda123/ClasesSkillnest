"""Comprueba el plan, las pruebas parciales y su aislamiento (Bloque 39).

Uso (desde la raíz del repo): python -m src.verificar_parciales
Imprime 5 resultados y termina con código 0 solo si todos se cumplen.
"""

import os
import re
import sys
import tempfile
from pathlib import Path

from src.verificar_defectos import copiar_proyecto, pasan

PLAN = Path("docs/pruebas_parciales.md")
PRUEBAS = Path("tests/parciales")
COLUMNAS = ["Componente", "Entrada", "Salida", "Doble", "Archivo", "Defecto introducido", "Detectado"]


def filas_del_plan(texto: str) -> list[dict]:
    """Filas de la tabla cuyo encabezado son las 7 columnas."""
    filas, dentro = [], False
    for linea in texto.splitlines():
        celdas = [c.strip() for c in re.split(r"(?<!\\)\|", linea.strip())[1:-1]]
        if celdas == COLUMNAS:
            dentro = True
        elif dentro and len(celdas) == len(COLUMNAS):
            if not all(set(c) <= set("-: ") for c in celdas):
                filas.append(dict(zip(COLUMNAS, celdas)))
        else:
            dentro = False
    return filas


def funciones_de_prueba(ruta: Path) -> list[str]:
    if not ruta.is_file():
        return []
    return re.findall(r"^def (test_\w+)", ruta.read_text(encoding="utf-8"), re.MULTILINE)


def comprobaciones():
    filas = filas_del_plan(PLAN.read_text(encoding="utf-8")) if PLAN.is_file() else []
    completas = [f for f in filas if all(f.values())]
    yield ("plan con al menos 4 componentes y 7 columnas",
           len(completas) >= 4 and len(completas) == len(filas)
           and all(f["Detectado"].lower() == "sí" for f in filas),
           f"{len(completas)} componentes completos de {len(filas)}")

    componentes = [f["Componente"].strip("`") for f in filas]
    pruebas = {c: funciones_de_prueba(PRUEBAS / f"test_{c}.py") for c in componentes}

    pocas = [c for c, nombres in pruebas.items() if len(nombres) < 3]
    yield ("un archivo por componente con 3 pruebas o más", bool(pruebas) and not pocas,
           f"faltan en {', '.join(pocas)}" if pocas else f"{sum(map(len, pruebas.values()))} pruebas")

    sin_contrato = [c for c, nombres in pruebas.items()
                    if not any(n.startswith("test_contrato") for n in nombres)]
    yield ("una prueba de contrato por componente", bool(pruebas) and not sin_contrato,
           f"sin contrato: {', '.join(sin_contrato)}" if sin_contrato else "todos la tienen")

    with tempfile.TemporaryDirectory() as carpeta:
        raiz = Path(carpeta)
        copiar_proyecto(raiz)
        limpio = {k: v for k, v in os.environ.items() if k not in ("GEMINI_API_KEY", "ENTORNO")}
        fallan = [c for c in componentes if not pasan(raiz, c, limpio)]
        yield ("las pruebas pasan sin .env, clave ni índice", bool(componentes) and not fallan,
               f"fallan: {', '.join(fallan)}" if fallan else "todas pasan en una copia limpia")

        ajeno = {**limpio, "GEMINI_API_KEY": "clave-falsa-del-entorno", "ENTORNO": "otro"}
        fallan = [c for c in componentes if not pasan(raiz, c, ajeno)]
        yield ("aisladas: el entorno real no cambia el resultado", bool(componentes) and not fallan,
               f"dependen del entorno: {', '.join(fallan)}" if fallan else "no lo leen")


if __name__ == "__main__":
    resultados = []
    for nombre, ok, evidencia in comprobaciones():
        resultados.append(ok)
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {evidencia}")
    sys.exit(0 if all(resultados) else 1)
