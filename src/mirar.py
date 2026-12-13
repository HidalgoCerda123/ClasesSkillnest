"""Muestra la petición y la respuesta completa de un escenario de la matriz (Bloque 42).

Uso (desde la raíz del repo): python -m src.mirar M-02
"""

import json
import sys

import httpx2

from src.ejecutar_escenarios import DESTINOS
from src.matriz_pruebas import MATRIZ

if __name__ == "__main__":
    filas = {fila["id"]: fila for fila in MATRIZ}
    if len(sys.argv) != 2 or sys.argv[1] not in filas:
        sys.exit(f"Indica un escenario: {', '.join(filas)}")
    fila = filas[sys.argv[1]]
    peticion = fila["peticion"]
    url = DESTINOS[peticion["destino"]] + peticion["ruta"]
    print(f"{fila['id']} {fila['escenario']}\n\n{peticion['metodo']} {url}")
    print(json.dumps(peticion.get("json"), ensure_ascii=False, indent=2))
    try:
        respuesta = httpx2.request(peticion["metodo"], url, json=peticion.get("json"), timeout=90)
    except httpx2.HTTPError as error:
        sys.exit(f"Sin respuesta ({type(error).__name__}): ¿está levantada la solución?")
    print(f"\nRespuesta {respuesta.status_code}:\n{respuesta.text}")
    print(f"\nEsperado: {json.dumps(fila['esperado'], ensure_ascii=False)}")
