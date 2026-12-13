"""Ejecuta la tabla de casos contra el servicio en marcha, por HTTP real (Bloque 36).

Uso (desde la raíz, con el servicio arrancado):
    python -m src.cliente_externo [http://127.0.0.1:8000]
Termina con código 0 solo si todos los casos pasan.
"""

import sys

import httpx2

from src.casos import CASOS, ejecutar_caso

SERVICIO = "http://127.0.0.1:8000"


def ejecutar_tabla(url: str) -> list[tuple]:
    """Devuelve (caso, ok, estado, cuerpo) por cada caso de la tabla."""
    with httpx2.Client(base_url=url, timeout=60) as cliente:
        try:
            cliente.get("/salud")
        except httpx2.ConnectError:
            sys.exit(f"No hay servicio en {url}. Arráncalo con: uvicorn src.servicio.main:app")
        resultados = []
        for caso in CASOS:
            try:
                resultados.append((caso, *ejecutar_caso(cliente, caso)))
            except httpx2.HTTPError as error:
                resultados.append((caso, False, None, type(error).__name__))
    return resultados


if __name__ == "__main__":
    resultados = ejecutar_tabla(sys.argv[1] if len(sys.argv) > 1 else SERVICIO)
    for caso, ok, estado, cuerpo in resultados:
        detalle = "" if ok else f" -> {cuerpo}"
        print(f"[{'PASA' if ok else 'FALLA'}] {caso['id']} {estado} {caso['descripcion']}{detalle}")
    pasan = sum(ok for _, ok, _, _ in resultados)
    print(f"\n{pasan} de {len(resultados)} casos pasan")
    sys.exit(0 if pasan == len(resultados) else 1)
