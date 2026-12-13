"""Ejecuta la Matriz de Pruebas y escribe su registro (Bloque 42).

Antes: docker compose up -d --build --wait
Uso (desde la raíz del repo):
    python -m src.ejecutar_matriz [--matriz MODULO] [--url URL_API] [--url-interfaz URL] [--escribir]
Termina con código 0 solo si todos los escenarios cumplen.
"""

import argparse
import hashlib
import importlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import httpx2

from src.ejecutar_escenarios import DESTINOS, evaluar

REGISTRO = Path("docs/matriz_pruebas.md")
PENDIENTE = "[COMPLETAR]"


def huella(matriz: list[dict]) -> str:
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


def ejecutar(fila: dict, destinos: dict, enviar=httpx2.request) -> dict:
    """{'cumple': bool, 'ocurrido': str} para una fila de la matriz."""
    peticion = fila["peticion"]
    try:
        respuesta = enviar(peticion["metodo"], destinos[peticion["destino"]] + peticion["ruta"],
                           json=peticion.get("json"), timeout=90)
    except httpx2.HTTPError as error:
        return {"cumple": False, "ocurrido": f"sin respuesta ({type(error).__name__})"}
    try:
        cuerpo = respuesta.json()
    except ValueError:
        cuerpo = {}
    fuentes = cuerpo.get("fuentes") if isinstance(cuerpo, dict) else None
    fallas = evaluar(fila["esperado"], respuesta.status_code, respuesta.text, fuentes)
    texto = f"{respuesta.status_code} {respuesta.text}"
    if fallas:
        texto = f"{'; '.join(fallas)}. Respuesta: {texto}"
    return {"cumple": not fallas, "ocurrido": texto[:220]}


def hallazgos_anteriores(registro: str) -> dict[str, str]:
    """Lo escrito a mano bajo cada '### M-xx', para no perderlo al regenerar."""
    partes = re.split(r"^### (\S+)\s*$", registro, flags=re.MULTILINE)
    return {id: texto.split("\n## ")[0].strip() for id, texto in zip(partes[1::2], partes[2::2])}


def celda(texto: str) -> str:
    return " ".join(str(texto).split()).replace("|", "\\|")


def redactar(matriz: list[dict], resultados: list[dict], fecha: str, anterior: str = "") -> str:
    cumplen = sum(r["cumple"] for r in resultados)
    lineas = [
        "# Matriz de Pruebas", "",
        f"- Fecha: {fecha}",
        f"- Huella de la matriz: {huella(matriz)}",
        f"- Resultado: {cumplen} de {len(matriz)} escenarios cumplen", "",
        "| Id | Tipo | Cubre | Escenario | Esperado | Ocurrido | Resultado |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for fila, resultado in zip(matriz, resultados):
        lineas.append("| " + " | ".join(map(celda, (
            fila["id"], fila["tipo"], ", ".join(fila["cubre"]), fila["escenario"],
            json.dumps(fila["esperado"], ensure_ascii=False), resultado["ocurrido"],
            "CUMPLE" if resultado["cumple"] else "FALLA"))) + " |")
    lineas += ["", "## Hallazgos", "",
               "Causa posible: defecto, expectativa, limitación o entorno."]
    previos = hallazgos_anteriores(anterior)
    for fila, resultado in zip(matriz, resultados):
        if not resultado["cumple"]:
            texto = previos.get(fila["id"], f"- Causa: {PENDIENTE}\n- Explicación: {PENDIENTE}\n- Decisión: {PENDIENTE}")
            lineas += ["", f"### {fila['id']}", "", texto]
    _, marca, correcciones = anterior.partition("\n## Correcciones\n")
    if marca:
        lineas += ["", "## Correcciones", "", correcciones.strip()]
    return "\n".join(lineas) + "\n"


if __name__ == "__main__":
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--matriz", default="src.matriz_pruebas")
    argumentos.add_argument("--url", default=DESTINOS["api"])
    argumentos.add_argument("--url-interfaz", default=DESTINOS["interfaz"])
    argumentos.add_argument("--escribir", action="store_true")
    opciones = argumentos.parse_args()

    matriz = importlib.import_module(opciones.matriz).MATRIZ
    destinos = {"api": opciones.url, "interfaz": opciones.url_interfaz}
    resultados = [ejecutar(fila, destinos) for fila in matriz]
    for fila, resultado in zip(matriz, resultados):
        print(f"[{'CUMPLE' if resultado['cumple'] else 'FALLA'}] {fila['id']} ({fila['tipo']}) "
              f"{fila['escenario']}")
        if not resultado["cumple"]:
            print(f"    {resultado['ocurrido']}")
    cumplen = sum(r["cumple"] for r in resultados)
    print(f"\n{cumplen} de {len(matriz)} escenarios cumplen")
    if opciones.escribir:
        anterior = REGISTRO.read_text(encoding="utf-8") if REGISTRO.is_file() else ""
        REGISTRO.write_text(redactar(matriz, resultados, f"{datetime.now():%Y-%m-%d %H:%M}", anterior),
                            encoding="utf-8")
        print(f"Registro escrito en {REGISTRO}")
    sys.exit(0 if cumplen == len(matriz) else 1)
