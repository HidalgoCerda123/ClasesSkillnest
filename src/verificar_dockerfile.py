"""Revisa 7 reglas del Dockerfile y .dockerignore sin construir nada (Bloque 37).

Uso (desde la raíz del repo):
    python -m src.verificar_dockerfile                       # el de la API
    python -m src.verificar_dockerfile interfaz/Dockerfile   # otro servicio
Revisa el .dockerignore que está junto al Dockerfile. Termina con código 0 solo si las 7 se cumplen.
"""

import re
import sys
from pathlib import Path


def instrucciones(dockerfile: str) -> list[tuple[str, str]]:
    """(INSTRUCCION, argumentos), sin comentarios y uniendo las líneas con \\."""
    sin_comentarios = "\n".join(
        linea for linea in dockerfile.splitlines() if not linea.lstrip().startswith("#"))
    unidas = re.sub(r"\\\s*\n", " ", sin_comentarios)
    pares = (linea.strip().split(None, 1) for linea in unidas.splitlines() if linea.strip())
    return [(par[0].upper(), par[1] if len(par) > 1 else "") for par in pares]


def revisar(dockerfile: str, dockerignore: str) -> list[tuple[str, bool]]:
    pasos = instrucciones(dockerfile)

    def argumentos(nombre):
        return [valor for instruccion, valor in pasos if instruccion == nombre]

    bases = [valor.split()[0] for valor in argumentos("FROM")]
    etiquetas = [base.rsplit("/", 1)[-1].partition(":")[2] for base in bases]

    instala = next((i for i, (n, v) in enumerate(pasos) if n == "RUN" and "pip install" in v), None)
    copias = [i for i, (n, v) in enumerate(pasos)
              if n == "COPY" and not all(origen.startswith("requirements") for origen in v.split()[:-1])]

    arranque = " ".join(argumentos("CMD")[-1:] + argumentos("ENTRYPOINT")[-1:])
    usuarios = argumentos("USER")
    declaradas = " ".join(argumentos("ENV") + argumentos("ARG"))
    ignorados = {linea.strip().rstrip("/") for linea in dockerignore.splitlines()}

    return [
        ("La base tiene una versión fija (no latest)",
         bool(etiquetas) and all(e and e != "latest" for e in etiquetas)),
        ("Las dependencias se instalan antes de copiar el código",
         instala is not None and bool(copias) and instala < min(copias)),
        ("El arranque escucha en 0.0.0.0", "0.0.0.0" in arranque),
        ("Se ejecuta con un usuario sin privilegios",
         bool(usuarios) and usuarios[-1].split(":")[0] not in ("root", "0")),
        ("Tiene HEALTHCHECK", any(v.upper() != "NONE" for v in argumentos("HEALTHCHECK"))),
        ("No hay secretos en ENV ni ARG",
         not re.search(r"KEY|TOKEN|SECRET|PASSWORD", declaradas, re.IGNORECASE)),
        (".dockerignore excluye .env, .git y .venv", {".env", ".git", ".venv"} <= ignorados),
    ]


if __name__ == "__main__":
    dockerfile = Path(sys.argv[1] if len(sys.argv) > 1 else "Dockerfile")
    archivos = [dockerfile, dockerfile.with_name(".dockerignore")]
    faltan = [str(a) for a in archivos if not a.is_file()]
    if faltan:
        sys.exit(f"No existe: {', '.join(faltan)}. Ejecuta esto desde la raíz del repo.")
    resultados = revisar(*(a.read_text(encoding="utf-8") for a in archivos))
    for regla, ok in resultados:
        print(f"[{'OK' if ok else 'FALLA'}] {regla}")
    cumplidas = sum(ok for _, ok in resultados)
    print(f"\n{cumplidas} de {len(resultados)} reglas cumplidas")
    sys.exit(0 if cumplidas == len(resultados) else 1)
