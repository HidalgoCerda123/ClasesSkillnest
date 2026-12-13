"""Busca secretos en lo que se subiría a Git y en el historial (Bloque 38).

Uso (desde la raíz del repo): python -m src.buscar_secretos
Termina con código 0 solo si no encuentra nada. Nunca imprime el secreto.
"""

import re
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values

PATRONES = {
    "clave de Google": r"AIza[0-9A-Za-z_\-]{35}",
    "clave sk-": r"\bsk-[A-Za-z0-9_\-]{20,}",
    "token de GitHub": r"\bgh[pousr]_[A-Za-z0-9]{36}",
    "clave privada": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    # Un valor largo, literal y pegado a un nombre de secreto.
    "asignación de secreto":
        r"(?:KEY|TOKEN|SECRET|PASSWORD)[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9_\-.]{24,}[\"']?(?![\w(.\[])",
}


def buscar(texto: str, valores_reales: list[str] = ()) -> list[str]:
    """Nombres de lo encontrado en un texto (sin el secreto)."""
    hallados = [nombre for nombre, patron in PATRONES.items() if re.search(patron, texto)]
    if any(valor in texto for valor in valores_reales):
        hallados.append("un valor de tu .env")
    return hallados


def git(*argumentos) -> str:
    return subprocess.run(["git", *argumentos], capture_output=True, check=True,
                          text=True, encoding="utf-8", errors="replace").stdout


def revisar_repo() -> list[str]:
    reales = [v for n, v in dotenv_values(".env").items()
              if v and len(v) >= 16 and re.search(r"KEY|TOKEN|SECRET|PASSWORD", n)]
    problemas = []
    # Lo versionado más lo nuevo que un "git add ." subiría.
    for ruta in git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split("\0"):
        if ruta and Path(ruta).is_file():
            texto = Path(ruta).read_bytes().decode("utf-8", errors="replace")
            problemas += [f"{ruta}: {hallazgo}" for hallazgo in buscar(texto, reales)]
    problemas += [f"historial de Git: {h}" for h in buscar(git("log", "--all", "-p"), reales)]
    if git("ls-files", ".env").strip():
        problemas.append(".env está versionado")
    return problemas


if __name__ == "__main__":
    problemas = revisar_repo()
    for problema in problemas:
        print(f"[FALLA] {problema}")
    print(f"\n{len(problemas)} secretos encontrados" if problemas else "Sin secretos en el repositorio")
    sys.exit(1 if problemas else 0)
