"""Comprueba que las dependencias del servicio están instaladas (Bloque 35).

Uso: python -m src.verificar_fastapi
"""

from importlib.metadata import version

if __name__ == "__main__":
    for paquete in ("fastapi", "uvicorn", "pydantic", "httpx2"):
        print(f"{paquete}: {version(paquete)}")
    from fastapi import FastAPI  # noqa: F401
    from fastapi.testclient import TestClient  # noqa: F401
    import uvicorn  # noqa: F401

    print("Importaciones correctas")
