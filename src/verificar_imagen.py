"""Ejecuta la imagen y comprueba su comportamiento (Bloque 37).

Requisitos: Docker activo, el puerto 8099 libre, la imagen ya construida
(docker build -t asistente-soporte .), GEMINI_API_KEY en .env y vectorstore/
creado (python -m src.indexar_corpus).

Uso (desde la raíz del repo): python -m src.verificar_imagen
Termina con código 0 solo si todo se cumple.
"""

import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx2
from dotenv import dotenv_values

from src.cliente_externo import ejecutar_tabla

IMAGEN = "asistente-soporte"
PUERTO = 8099
URL = f"http://127.0.0.1:{PUERTO}"

# Corre dentro del contenedor. La clave llega por la entrada estándar para que
# no aparezca en la línea de comandos.
BUSCAR_CLAVE = """
import os, pathlib, sys
clave = sys.stdin.buffer.read().strip()
halladas = [n for n in os.environ
            if any(p in n for p in ("KEY", "TOKEN", "SECRET", "PASSWORD")) and n != "GPG_KEY"]
for ruta in pathlib.Path("/app").rglob("*"):
    if ruta.name == ".env" or (clave and ruta.is_file() and clave in ruta.read_bytes()):
        halladas.append(str(ruta))
print(", ".join(halladas))
"""


def docker(*argumentos, entrada=None, entorno=None) -> str:
    """Ejecuta un comando de Docker y devuelve su salida; falla si Docker falla."""
    proceso = subprocess.run(
        ["docker", *argumentos], input=entrada, env=entorno, capture_output=True,
        text=True, encoding="utf-8", errors="replace")
    if proceso.returncode != 0:
        raise RuntimeError(proceso.stderr.strip() or f"docker {argumentos[0]} falló")
    return proceso.stdout.strip()


def puerto_libre() -> bool:
    with socket.socket() as conexion:
        return conexion.connect_ex(("127.0.0.1", PUERTO)) != 0


def esperar_sano(nombre: str, segundos: int = 90) -> str:
    """Espera el HEALTHCHECK y el puerto publicado; devuelve el último estado."""
    estado = "sin respuesta"
    for _ in range(segundos):
        estado = docker("inspect", "-f", "{{.State.Status}}/{{.State.Health.Status}}", nombre)
        if estado.startswith("exited"):
            break
        if estado == "running/healthy":
            httpx2.get(f"{URL}/salud", timeout=5).raise_for_status()
            return estado
        time.sleep(1)
    raise RuntimeError(f"no quedó sano ({estado}): {docker('logs', '--tail', '20', nombre)}")


def arrancar(nombre: str, *opciones, entorno=None) -> None:
    docker("run", "-d", "--name", nombre, "-p", f"127.0.0.1:{PUERTO}:8000",
           *opciones, IMAGEN, entorno=entorno)


def informar(nombre: str, ok: bool, evidencia: str) -> bool:
    print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {evidencia}")
    return ok


def verificar(clave: str) -> list[bool]:
    sin_clave = f"verificacion-sin-clave-{os.getpid()}"
    con_clave = f"verificacion-con-clave-{os.getpid()}"
    resultados = []
    try:
        arrancar(sin_clave)
        resultados.append(informar("responde sin clave", True, esperar_sano(sin_clave)))

        uid = docker("exec", sin_clave, "id", "-u")
        resultados.append(informar("no corre como administrador", uid != "0", f"uid {uid}"))

        halladas = docker("exec", "-i", sin_clave, "python", "-c", BUSCAR_CLAVE, entrada=clave)
        historial = docker("history", "--no-trunc", IMAGEN) + docker("inspect", IMAGEN)
        if clave and clave in historial:
            halladas = f"{halladas} la clave aparece en el historial de la imagen".strip()
        resultados.append(informar("no lleva claves dentro", not halladas, halladas or "ninguna"))

        docker("rm", "-f", sin_clave)
        if not clave:
            resultados.append(informar("pasa la tabla de casos", False, "falta GEMINI_API_KEY en .env"))
            return resultados

        # "-e GEMINI_API_KEY" sin valor: Docker la toma del entorno de este proceso.
        arrancar(con_clave, "-e", "GEMINI_API_KEY",
                 "-v", f"{Path('vectorstore').resolve()}:/app/vectorstore",
                 entorno={**os.environ, "GEMINI_API_KEY": clave})
        esperar_sano(con_clave)
        casos = ejecutar_tabla(URL)
        fallan = [caso["id"] for caso, ok, _, _ in casos if not ok]
        resultados.append(informar(
            "pasa la tabla de casos", not fallan,
            f"{len(casos) - len(fallan)} de {len(casos)}" + (f"; fallan {', '.join(fallan)}" if fallan else "")))
    except (RuntimeError, httpx2.HTTPError) as error:
        resultados.append(informar("ejecución del contenedor", False, str(error)))
    finally:
        for nombre in (sin_clave, con_clave):
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)
    return resultados


if __name__ == "__main__":
    if shutil.which("docker") is None:
        sys.exit("No se encontró el comando docker: instala Docker Desktop y ábrelo.")
    try:
        docker("ps")
        docker("image", "inspect", IMAGEN)
    except RuntimeError as error:
        sys.exit(f"Docker no está activo o falta la imagen (docker build -t {IMAGEN} .): {error}")
    if not puerto_libre():
        sys.exit(f"El puerto {PUERTO} está ocupado: libéralo y vuelve a ejecutar.")
    if not Path("vectorstore/chroma.sqlite3").is_file():
        sys.exit("Falta vectorstore/: créalo con python -m src.indexar_corpus")
    resultados = verificar(dotenv_values(".env").get("GEMINI_API_KEY") or "")
    print(f"\n{sum(resultados)} de {len(resultados)} comprobaciones correctas")
    sys.exit(0 if resultados and all(resultados) else 1)
