"""Comprueba la cobertura de la tabla y escribe docs/registro_pruebas.md (Bloque 36).

Uso (desde la raíz, con el servicio arrancado):
    python -m src.registrar_pruebas [http://127.0.0.1:8000]
Termina con código 0 solo si la tabla cubre lo exigido y todos los casos pasan.
"""

import sys
from datetime import datetime
from pathlib import Path

from src.casos import CASOS
from src.cliente_externo import SERVICIO, ejecutar_tabla

SALIDA = Path("docs/registro_pruebas.md")


def faltas_de_cobertura(casos: list[dict]) -> list[str]:
    validos = sum(caso["id"].startswith("V-") for caso in casos)
    invalidos = sum(caso["id"].startswith("I-") for caso in casos)
    faltas = []
    if validos < 3:
        faltas.append(f"hay {validos} casos válidos y se piden 3")
    if invalidos < 5:
        faltas.append(f"hay {invalidos} casos inválidos y se piden 5")
    faltas += [f"ningún caso espera un {estado}"
               for estado in (404, 405, 422) if not any(c["estado"] == estado for c in casos)]
    if len({caso["id"] for caso in casos}) != len(casos):
        faltas.append("hay identificadores repetidos")
    return faltas


def redactar(url: str, resultados: list[tuple], fecha: str) -> str:
    pasan = sum(ok for _, ok, _, _ in resultados)
    filas = [
        f"| {caso['id']} | {caso['descripcion']} | {caso['metodo']} `{caso['ruta']}` "
        f"| {caso['estado']} | {estado} | {'PASA' if ok else 'FALLA'} |"
        for caso, ok, estado, _ in resultados
    ]
    return "\n".join([
        "# Registro de pruebas del servicio",
        "",
        f"- Fecha: {fecha}",
        f"- Servicio: {url}",
        f"- Resultado: {pasan} de {len(resultados)} casos pasan",
        "",
        "| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |",
        "| --- | --- | --- | --- | --- | --- |",
        *filas,
        "",
    ])


if __name__ == "__main__":
    faltas = faltas_de_cobertura(CASOS)
    if faltas:
        sys.exit("Cobertura insuficiente: " + "; ".join(faltas))
    url = sys.argv[1] if len(sys.argv) > 1 else SERVICIO
    resultados = ejecutar_tabla(url)
    SALIDA.write_text(redactar(url, resultados, f"{datetime.now():%Y-%m-%d %H:%M}"), encoding="utf-8")
    fallos = sum(not ok for _, ok, _, _ in resultados)
    print(f"{SALIDA} escrito: {len(resultados) - fallos} de {len(resultados)} casos pasan")
    sys.exit(1 if fallos else 0)
