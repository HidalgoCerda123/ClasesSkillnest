"""Ejecuta los escenarios contra la solución levantada con Compose (Bloque 40).

Antes: docker compose up -d --build --wait
Uso (desde la raíz del repo):
    python -m src.ejecutar_escenarios [--dos-veces]
Termina con código 0 solo si todos se cumplen (y, con --dos-veces, igual las dos).
"""

import re
import sys
import time

import httpx2

from src.escenarios import ESCENARIOS

DESTINOS = {"interfaz": "http://127.0.0.1:8080", "api": "http://127.0.0.1:8000"}
FRASES_SIN_INFORMACION = ("no alcanza", "no hay información", "no tengo información",
                          "no encuentro", "no contiene", "no menciona")


def normalizar(texto: str) -> str:
    """Minúsculas y sin separador de miles: "$40.000" equivale a "$40000"."""
    return re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", "", texto.lower())


def evaluar(escenario: dict, estado: int, texto: str, fuentes: list[str] | None) -> list[str]:
    """Expectativas incumplidas; lista vacía si el escenario se cumple."""
    fallas = []
    if estado != escenario["estado"]:
        fallas.append(f"estado {estado}, se esperaba {escenario['estado']}")
    normalizado = normalizar(texto)
    fallas += [f"no dice «{t}»" for t in escenario.get("contiene", []) if normalizar(t) not in normalizado]
    if "fuentes" in escenario:
        esperadas, citadas = escenario["fuentes"], fuentes or []
        if (not esperadas and citadas) or not set(esperadas) <= set(citadas):
            fallas.append(f"fuentes {citadas}, se esperaba {esperadas}")
    if escenario.get("sin_informacion") and not any(f in normalizado for f in FRASES_SIN_INFORMACION):
        fallas.append("no dice que la documentación no alcanza")
    return fallas


def ejecutar(escenario: dict) -> tuple[list[str], str]:
    """(fallas, respuesta recibida)."""
    try:
        respuesta = httpx2.request(
            escenario["metodo"], DESTINOS[escenario["destino"]] + escenario["ruta"],
            json=escenario.get("json"), timeout=90)
    except httpx2.HTTPError as error:
        return [f"sin respuesta ({type(error).__name__})"], ""
    try:
        cuerpo = respuesta.json()
    except ValueError:
        cuerpo = {}
    fuentes = cuerpo.get("fuentes") if isinstance(cuerpo, dict) else None
    return evaluar(escenario, respuesta.status_code, respuesta.text, fuentes), respuesta.text


def corrida(mostrar: bool = True) -> set[str]:
    """Ejecuta todos y devuelve los identificadores cumplidos."""
    cumplidos = set()
    inicio = time.perf_counter()
    for escenario in ESCENARIOS:
        fallas, texto = ejecutar(escenario)
        if not fallas:
            cumplidos.add(escenario["id"])
        if mostrar:
            print(f"[{'CUMPLE' if not fallas else 'FALLA'}] {escenario['id']} "
                  f"({escenario['categoria']}) {escenario['descripcion']}")
            if fallas:
                print(f"    {'; '.join(fallas)}\n    respuesta: {texto[:260]}")
    if mostrar:
        print(f"\n{len(cumplidos)} de {len(ESCENARIOS)} escenarios cumplidos "
              f"en {time.perf_counter() - inicio:.1f} s")
    return cumplidos


if __name__ == "__main__":
    primera = corrida()
    iguales = True
    if "--dos-veces" in sys.argv:
        segunda = corrida(mostrar=False)
        iguales = primera == segunda
        print(f"Segunda corrida: {len(segunda)} de {len(ESCENARIOS)}; "
              + ("mismos resultados" if iguales else f"CAMBIAN {sorted(primera ^ segunda)}"))
    sys.exit(0 if iguales and len(primera) == len(ESCENARIOS) else 1)
