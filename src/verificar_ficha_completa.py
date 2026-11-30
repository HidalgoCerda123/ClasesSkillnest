"""Verifica la ficha de diseño funcional completa, capa por capa (Bloque 34).

Uso (siempre desde la raíz del repo): python -m src.verificar_ficha_completa
Reutiliza verificar_ficha.py (secciones 1 a 3) y ficha_datos.py (criterios y plan).
"""

import datetime
import os
import re
import sys

from src.ficha_datos import extraer_datos, leer_ficha
from src.resumen_ficha import analizar
from src.verificar_ficha import RUTA_FICHA, verificar

RUTA_REVISION = "docs/revision_alcance.md"

RE_REVISOR = re.compile(r"^Revisor: (\S.*) \((par del programa|autorrevisión)\)$")
RE_FECHA = re.compile(r"^Fecha: (\d{4}-\d{2}-\d{2})$")
RE_HALLAZGO = re.compile(r"^- Hallazgo (\d+)(?: \(criterio \d+\))?: (\S.*)$")
RE_DECISION = re.compile(r"^  Decisión: (aceptado|rechazado|aplazado) [—–-] (\S.*)$")
RE_ACIERTO = re.compile(r"^- Acierto: (\S.*)$")


def verificar_pendientes_4_y_5(datos: dict) -> list[str]:
    return [
        f"La sección {n} todavía tiene marcas [COMPLETAR] o [PENDIENTE]"
        for n in (4, 5)
        if re.search(r"\[(COMPLETAR|PENDIENTE)", datos["secciones"].get(n, ""))
    ]


def verificar_revision(ruta: str = RUTA_REVISION) -> list[str]:
    if not os.path.exists(ruta):
        return [f"No existe {ruta}"]
    with open(ruta, encoding="utf-8") as archivo:
        lineas = archivo.read().splitlines()
    problemas = []

    if not lineas or lineas[0] != "# Revisión del alcance":
        problemas.append("La primera línea debe ser '# Revisión del alcance'")
    if not any(RE_REVISOR.match(l) for l in lineas):
        problemas.append("Falta 'Revisor: Nombre Apellido (par del programa)' o '(autorrevisión)'")
    fechas = [m.group(1) for l in lineas if (m := RE_FECHA.match(l))]
    if not fechas:
        problemas.append("Falta 'Fecha: AAAA-MM-DD'")
    else:
        try:
            datetime.date.fromisoformat(fechas[0])
        except ValueError:
            problemas.append(f"La fecha {fechas[0]} no es válida")

    hallazgos = 0
    for i, linea in enumerate(lineas):
        if RE_HALLAZGO.match(linea):
            hallazgos += 1
            siguiente = lineas[i + 1] if i + 1 < len(lineas) else ""
            if not RE_DECISION.match(siguiente):
                problemas.append(
                    f"'{linea[:30]}...' no tiene su línea '  Decisión: aceptado|rechazado|aplazado — ...' "
                    "(con dos espacios de sangría) justo debajo"
                )
    if hallazgos < 2:
        problemas.append(f"Hay {hallazgos} hallazgos con el formato esperado (mínimo 2)")
    if not any(RE_ACIERTO.match(l) for l in lineas):
        problemas.append("Falta al menos un '- Acierto: ...'")
    return problemas


def verificar_por_capas() -> list[tuple[str, list[str]]]:
    if not os.path.exists(RUTA_FICHA):
        return [("Existencia de la ficha", [f"No existe {RUTA_FICHA}"])]
    datos = extraer_datos(leer_ficha())
    return [
        ("Secciones 1 a 3", verificar()),
        ("Marcas pendientes en las secciones 4 y 5", verificar_pendientes_4_y_5(datos)),
        ("Formato y cobertura de criterios y plan", analizar(datos)),
        ("Registro de la revisión", verificar_revision()),
    ]


if __name__ == "__main__":
    capas = verificar_por_capas()
    fallo = False
    for nombre, problemas in capas:
        if problemas:
            fallo = True
            print(f"[FALLA] {nombre}")
            for problema in problemas:
                print(f"    - {problema}")
        else:
            print(f"[OK]    {nombre}")
    if fallo:
        sys.exit(1)
    print("\nFicha verificada: las cinco secciones son coherentes")
