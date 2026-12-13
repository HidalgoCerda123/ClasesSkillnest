"""Revisa que la entrega del Bloque 38 esté completa.

Uso (desde la raíz del repo): python -m src.verificar_entrega
No levanta nada; para eso está src.verificar_stack. Código 0 solo si todo se cumple.
"""

import re
import sys
from pathlib import Path

from src.buscar_secretos import git, revisar_repo
from src.verificar_dockerfile import revisar

ARCHIVOS = ["compose.yaml", "Dockerfile", ".dockerignore", "interfaz/Dockerfile",
            "interfaz/.dockerignore", ".env.example", ".gitignore", "README.md",
            "docs/verificacion_cruzada.md", "src/verificar_stack.py", "src/buscar_secretos.py"]


def leer(ruta: str) -> str:
    return Path(ruta).read_text(encoding="utf-8") if Path(ruta).is_file() else ""


def comprobaciones():
    faltan = [ruta for ruta in ARCHIVOS if not Path(ruta).is_file()]
    yield "están todos los archivos", not faltan, ", ".join(faltan) or f"{len(ARCHIVOS)} archivos"

    for carpeta in ("", "interfaz/"):
        reglas = revisar(leer(f"{carpeta}Dockerfile"), leer(f"{carpeta}.dockerignore"))
        cumplidas = sum(ok for _, ok in reglas)
        yield f"{carpeta}Dockerfile", cumplidas == len(reglas), f"{cumplidas} de {len(reglas)} reglas"

    secretos = revisar_repo()
    yield "sin secretos en el repo", not secretos, "; ".join(secretos) or "ninguno"
    yield ".env no está versionado", not git("ls-files", ".env").strip(), ".gitignore lo excluye"

    faltan = [t for t in ("Arranque", "Configuración", "Comprobación")
              if f"## {t}" not in leer("README.md")]
    yield "README: arranque, configuración y comprobación", not faltan, ", ".join(faltan) or "completo"

    documento = leer("docs/verificacion_cruzada.md")
    criterios = re.findall(r"^\| C\d \|[^|]*\| (Cumple|No cumple) \|", documento, re.MULTILINE)
    yield ("verificación cruzada: 6 criterios y hallazgos",
           len(criterios) == 6 and "## Hallazgos" in documento,
           f"{len(criterios)} criterios, {criterios.count('Cumple')} cumplen")


if __name__ == "__main__":
    resultados = list(comprobaciones())
    for nombre, ok, evidencia in resultados:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {evidencia}")
    if "Pendiente." in leer("docs/verificacion_cruzada.md"):
        print("[AVISO] falta la revisión de un compañero en docs/verificacion_cruzada.md")
    correctas = sum(ok for _, ok, _ in resultados)
    print(f"\n{correctas} de {len(resultados)} comprobaciones correctas")
    sys.exit(0 if correctas == len(resultados) else 1)
