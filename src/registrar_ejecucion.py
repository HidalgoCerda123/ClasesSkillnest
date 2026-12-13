"""Genera docs/registro_ejecucion.md con la evidencia de una ejecución (Bloque 41).

La zona entre AUTO:INICIO y AUTO:FIN la escribe este script: no se edita a mano.
Las secciones de abajo son manuales y se conservan al volver a generar.

Antes: docker compose up -d --build --wait
Uso (desde la raíz del repo): python -m src.registrar_ejecucion
"""

import hashlib
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import httpx2

from src.buscar_secretos import buscar, git
from src.consumir_gemini import MODELO
from src.ejecutar_escenarios import DESTINOS, corrida
from src.escenarios import ESCENARIOS
from src.verificar_ejecucion import BITACORA, filas

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO, FIN = "<!-- AUTO:INICIO -->", "<!-- AUTO:FIN -->"
SECCIONES = ("Qué se observó", "Qué no se probó", "Siguiente paso")
# Lo que, si cambia, deja la evidencia desactualizada.
CODIGO = ("src", "interfaz", "tests", "compose.yaml", "Dockerfile", "requirements.txt",
          "requirements-dev.txt", "pytest.ini")


def huella_del_codigo() -> str:
    """Resumen del contenido del código, igual con finales de línea de Windows o Linux."""
    rutas = git("ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", *CODIGO)
    resumen = hashlib.sha256()
    for ruta in sorted(filter(None, rutas.split("\0"))):
        if Path(ruta).is_file():
            resumen.update(ruta.encode() + b"\0" + Path(ruta).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return resumen.hexdigest()[:16]


def firma(cuerpo: str) -> str:
    return hashlib.sha256(cuerpo.strip().replace("\r\n", "\n").encode()).hexdigest()[:16]


def zona_automatica(hechos: list[tuple[str, str]]) -> str:
    cuerpo = "\n".join(["| Hecho | Valor |", "| --- | --- |",
                        *(f"| {nombre} | {valor} |" for nombre, valor in hechos)])
    return f"{INICIO}\n{cuerpo}\n\nFirma: {firma(cuerpo)}\n{FIN}"


def documento(zona: str, anterior: str) -> str:
    """El registro nuevo, conservando lo escrito a mano después de la zona automática."""
    if FIN in anterior:
        manual = anterior.split(FIN, 1)[1]
    else:
        manual = "".join(f"\n\n## {titulo}\n\n[COMPLETAR]" for titulo in SECCIONES) + "\n"
    return ("# Registro de la ejecución completa\n\n"
            "La tabla la genera `python -m src.registrar_ejecucion`; no la edites a mano.\n\n"
            f"{zona}{manual}")


def recoger_hechos() -> list[tuple[str, str]]:
    pruebas = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:warnings"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
    resumen = re.search(r"(\d+ passed.*?|\d+ failed.*?) in [\d.]+s", pruebas.stdout)
    salud = httpx2.get(f"{DESTINOS['api']}/salud", timeout=10).json()
    primera, segunda = corrida(mostrar=False), corrida(mostrar=False)
    iteraciones = filas(BITACORA.read_text(encoding="utf-8"))
    pendiente = git("status", "--porcelain", "--", *CODIGO).strip()
    return [
        ("Fecha", f"{datetime.now():%Y-%m-%d %H:%M}"),
        ("Commit", git("rev-parse", "--short", "HEAD").strip()),
        ("Código sin confirmar", "sí" if pendiente else "no"),
        ("Huella del código", huella_del_codigo()),
        ("Modelo", f"{MODELO} (real)" if salud["modelo_configurado"] else "sin configurar"),
        ("Componentes de respaldo", "ninguno"),
        ("Entorno del servicio", salud["entorno"]),
        ("Pruebas (pytest)", resumen.group(1) if resumen else "sin resumen"),
        ("Escenarios cumplidos", f"{len(primera)} de {len(ESCENARIOS)}"),
        ("Dos corridas iguales", "sí" if primera == segunda else "no"),
        ("Iteraciones de ajuste", str(len(iteraciones))),
        ("Ajustes conservados", str(sum(f["Decisión"] == "conservar" for f in iteraciones))),
    ]


if __name__ == "__main__":
    try:
        hechos = recoger_hechos()
    except httpx2.HTTPError:
        sys.exit("La solución no responde. Levántala con: docker compose up -d --build --wait")
    anterior = REGISTRO.read_text(encoding="utf-8") if REGISTRO.is_file() else ""
    texto = documento(zona_automatica(hechos), anterior)
    hallados = buscar(texto)
    if hallados:
        sys.exit(f"No escribo el registro, parece contener: {', '.join(hallados)}")
    REGISTRO.write_text(texto, encoding="utf-8")
    for nombre, valor in hechos:
        print(f"{nombre}: {valor}")
    if anterior:
        print("\nSe conservaron las secciones manuales: revisa que sigan siendo ciertas.")
