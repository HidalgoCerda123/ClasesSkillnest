"""Resume la cobertura de la ficha antes de pedir la revisión (Bloque 34).

Uso (desde la raíz): python -m src.resumen_ficha
Termina con código 1 si hay imprescindibles o RNF sin criterio, horas fuera
del tope, o criterios e hitos sueltos.
"""

import sys

from src.ficha_datos import extraer_datos, leer_ficha
from src.presupuesto_alcance import planificar

MIN_HITOS, MAX_HITOS = 3, 6
PALABRAS_RESERVA = ("pruebas", "documentación", "defensa")


def analizar(datos: dict) -> list[str]:
    """Devuelve la lista de problemas de cobertura y de horas."""
    problemas = []
    criterios, hitos = datos["criterios"], datos["hitos"]
    definidos = set(datos["rf"]) | set(datos["rnf"])
    ids_ca = {c["id"] for c in criterios}

    if datos["lineas_ca"] != len(criterios):
        problemas.append("Hay líneas '- CA-..' que no tienen el formato '- CA-01 (RF-01): texto'")
    if datos["lineas_hito"] != len(hitos):
        problemas.append("Hay líneas '- H..' que no tienen el formato '- H1 (3 h): ... Cubre: ... Se comprueba con: ...'")
    if not criterios:
        problemas.append("No hay criterios de aceptación")
    if not any("caso negativo" in c["texto"].lower() for c in criterios):
        problemas.append("Ningún criterio es un caso negativo (debe decir 'Caso negativo:')")

    con_criterio = {ref for c in criterios for ref in c["refs"]}
    for rf in datos["imprescindibles"]:
        if rf not in con_criterio:
            problemas.append(f"{rf} es imprescindible y no tiene ningún criterio")
    for rnf in datos["rnf"]:
        if rnf not in con_criterio:
            problemas.append(f"{rnf} no tiene ningún criterio")
    for c in criterios:
        for ref in c["refs"]:
            if ref not in definidos:
                problemas.append(f"{c['id']} apunta a {ref}, que no está definido en la sección 2")

    if not MIN_HITOS <= len(hitos) <= MAX_HITOS:
        problemas.append(f"Hay {len(hitos)} hitos (deben ser de {MIN_HITOS} a {MAX_HITOS})")
    comprobados = {ca for h in hitos for ca in h["comprueba"]}
    cubiertos = {ref for h in hitos for ref in h["cubre"]}
    for h in hitos:
        if not h["cubre"] or any(ref not in definidos for ref in h["cubre"]):
            problemas.append(f"{h['id']} no cubre requerimientos válidos")
        if not h["comprueba"] or any(ca not in ids_ca for ca in h["comprueba"]):
            problemas.append(f"{h['id']} no se comprueba con criterios existentes")
    for c in criterios:
        if c["id"] not in comprobados:
            problemas.append(f"{c['id']} está suelto: ningún hito lo usa para comprobarse")
    for rf in datos["imprescindibles"]:
        if rf not in cubiertos:
            problemas.append(f"{rf} es imprescindible y ningún hito lo cubre")
    if hitos and not all(p in hitos[-1]["descripcion"].lower() for p in PALABRAS_RESERVA):
        problemas.append("El último hito debe ser la reserva de pruebas, documentación y defensa")

    disponibles, margen = datos["horas_disponibles"], datos["margen"]
    if disponibles is None or margen is None:
        problemas.append("Faltan las líneas 'Horas disponibles: N h' y 'Margen de imprevistos: N h'")
    else:
        planificadas = sum(h["horas"] for h in hitos)
        tope = disponibles - margen
        if planificadas > tope:
            problemas.append(f"Las horas planificadas ({planificadas} h) superan el tope ({tope} h)")
        construccion = sum(h["horas"] for h in hitos[:-1])
        esperado = planificar()["usadas"]
        if abs(construccion - esperado) > 0.01:
            problemas.append(
                f"Las horas de construcción de los hitos ({construccion} h) no coinciden con "
                f"presupuesto_alcance.py ({esperado} h)"
            )
    return problemas


def imprimir_resumen(datos: dict) -> None:
    con_criterio = {ref for c in datos["criterios"] for ref in c["refs"]}
    print("Imprescindibles y RNF con criterio:")
    for id_ in datos["imprescindibles"] + list(datos["rnf"]):
        n = sum(id_ in c["refs"] for c in datos["criterios"])
        print(f"  {id_:<7} {n} criterio(s) {'' if id_ in con_criterio else '<- SIN CRITERIO'}")
    planificadas = sum(h["horas"] for h in datos["hitos"])
    if datos["horas_disponibles"] is not None and datos["margen"] is not None:
        tope = datos["horas_disponibles"] - datos["margen"]
        print(f"\nHoras: {planificadas} h planificadas de un tope de {tope} h "
              f"({datos['horas_disponibles']} h menos {datos['margen']} h de margen)")
    print(f"Criterios: {len(datos['criterios'])} | hitos: {len(datos['hitos'])}")


if __name__ == "__main__":
    datos = extraer_datos(leer_ficha())
    imprimir_resumen(datos)
    problemas = analizar(datos)
    if problemas:
        print("\nProblemas:")
        for problema in problemas:
            print(f"  - {problema}")
        sys.exit(1)
    print("\nResumen OK: sin criterios ni hitos sueltos y con las horas dentro del tope.")
