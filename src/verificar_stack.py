"""Comprueba la solución completa levantada con Docker Compose (Bloque 38).

Antes: docker compose up -d --build --wait
Uso (desde la raíz del repo): python -m src.verificar_stack
Termina con código 0 solo si todo se cumple.
"""

import json
import subprocess
import sys

import httpx2

from src.cliente_externo import ejecutar_tabla

API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"


def compose(*argumentos) -> str:
    proceso = subprocess.run(["docker", "compose", *argumentos], capture_output=True,
                             text=True, encoding="utf-8", errors="replace")
    if proceso.returncode != 0:
        raise RuntimeError(proceso.stderr.strip() or "docker compose falló")
    return proceso.stdout


def configuracion() -> tuple[bool, str]:
    servicios = json.loads(compose("config", "--format", "json"))["services"]
    etiquetas = [s.get("image", "").rsplit("/", 1)[-1].partition(":")[2] for s in servicios.values()]
    dependencia = servicios.get("interfaz", {}).get("depends_on", {}).get("api", {})
    api_url = servicios.get("interfaz", {}).get("environment", {}).get("API_URL")
    ok = (len(servicios) >= 2 and all(e and e != "latest" for e in etiquetas)
          and dependencia.get("condition") == "service_healthy" and api_url == "http://api:8000")
    return ok, f"servicios={sorted(servicios)} versiones={etiquetas} API_URL={api_url}"


def servicios_sanos() -> tuple[bool, str]:
    lineas = [json.loads(l) for l in compose("ps", "--format", "json").splitlines() if l.strip()]
    estados = {l["Service"]: l["Health"] for l in lineas}
    return estados == {"api": "healthy", "interfaz": "healthy"}, str(estados)


def clave_entregada() -> tuple[bool, str]:
    salud = httpx2.get(f"{API}/salud", timeout=10).json()
    return salud["modelo_configurado"] is True, str(salud)


def interfaz_llega_a_la_api() -> tuple[bool, str]:
    r = httpx2.get(f"{INTERFAZ}/salud-api", timeout=10)
    return r.status_code == 200 and r.json()["estado"] == "ok", f"{r.status_code} {r.text}"


def pregunta_de_extremo_a_extremo() -> tuple[bool, str]:
    r = httpx2.post(f"{INTERFAZ}/preguntar", timeout=90,
                    json={"pregunta": "¿Cuántas veces se reintenta una llamada?"})
    ok = r.status_code == 200 and "reintentos.md" in r.json()["fuentes"]
    return ok, f"{r.status_code} {r.text[:120]}"


def tabla_de_casos() -> tuple[bool, str]:
    casos = ejecutar_tabla(API)
    fallan = [caso["id"] for caso, ok, _, _ in casos if not ok]
    return not fallan, f"{len(casos) - len(fallan)} de {len(casos)} {' '.join(fallan)}".strip()


COMPROBACIONES = [configuracion, servicios_sanos, clave_entregada, interfaz_llega_a_la_api,
                  pregunta_de_extremo_a_extremo, tabla_de_casos]

if __name__ == "__main__":
    fallos = 0
    for comprobacion in COMPROBACIONES:
        try:
            ok, evidencia = comprobacion()
        except (Exception, SystemExit) as error:
            ok, evidencia = False, f"{type(error).__name__}: {error}"
        fallos += not ok
        print(f"[{'OK' if ok else 'FALLA'}] {comprobacion.__name__}: {evidencia}")
    print(f"\n{len(COMPROBACIONES) - fallos} de {len(COMPROBACIONES)} comprobaciones correctas")
    sys.exit(1 if fallos else 0)
