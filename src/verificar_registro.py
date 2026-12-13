"""Comprueba 6 condiciones del registro de ejecución; no necesita Docker (Bloque 41).

Uso (desde la raíz del repo): python -m src.verificar_registro
Termina con código 0 solo si las 6 se cumplen.
"""

import re
import sys

from dotenv import dotenv_values

from src.buscar_secretos import buscar
from src.registrar_ejecucion import FIN, INICIO, REGISTRO, SECCIONES, firma, huella_del_codigo


def zona(texto: str) -> tuple[dict[str, str], bool]:
    """(hechos, True si la zona automática no se ha tocado)."""
    if texto.count(INICIO) != 1 or texto.count(FIN) != 1:
        return {}, False
    contenido = texto.split(INICIO, 1)[1].split(FIN, 1)[0]
    cuerpo, _, anotada = contenido.partition("\nFirma: ")
    hechos = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", cuerpo, re.MULTILINE))
    return hechos, anotada.strip() == firma(cuerpo)


def secciones_manuales(texto: str) -> dict[str, str]:
    partes = re.split(r"^## (.+)$", texto.split(FIN, 1)[-1], flags=re.MULTILINE)
    return {titulo.strip(): cuerpo.strip() for titulo, cuerpo in zip(partes[1::2], partes[2::2])}


def revisar(texto: str, huella_actual: str, valores_reales: list[str] = ()) -> list[tuple[str, bool, str]]:
    hechos, intacta = zona(texto)
    manuales = secciones_manuales(texto)
    incompletas = [t for t in SECCIONES
                   if len(manuales.get(t, "")) < 40 or "[COMPLETAR]" in manuales.get(t, "")]
    escenarios = re.fullmatch(r"(\d+) de (\d+)", hechos.get("Escenarios cumplidos", ""))
    pruebas = hechos.get("Pruebas (pytest)", "")
    completa = bool(escenarios) and escenarios[1] == escenarios[2]
    respaldo = hechos.get("Componentes de respaldo", "")
    declarado = respaldo == "ninguno" or (bool(respaldo)
                                          and "respaldo" in manuales.get("Qué no se probó", "").lower())
    secretos = buscar(texto, valores_reales)
    return [
        ("REG-1 zona automática presente y sin editar", intacta, "firma correcta" if intacta else "no coincide"),
        ("REG-2 las 3 secciones manuales están escritas", not incompletas,
         f"faltan: {', '.join(incompletas)}" if incompletas else "completas"),
        ("REG-3 el código no cambió desde la ejecución",
         hechos.get("Huella del código") == huella_actual, f"huella actual {huella_actual}"),
        ("REG-4 la ejecución registrada fue completa",
         completa and "passed" in pruebas and "failed" not in pruebas
         and hechos.get("Dos corridas iguales") == "sí",
         f"{hechos.get('Escenarios cumplidos')}; {pruebas}"),
        ("REG-5 el respaldo usado está declarado", declarado, respaldo or "sin dato"),
        ("REG-6 no contiene secretos", not secretos, ", ".join(secretos) or "ninguno"),
    ]


if __name__ == "__main__":
    if not REGISTRO.is_file():
        sys.exit(f"No existe {REGISTRO}: genéralo con python -m src.registrar_ejecucion")
    reales = [v for n, v in dotenv_values(".env").items() if "KEY" in n and v and len(v) >= 16]
    resultados = revisar(REGISTRO.read_text(encoding="utf-8"), huella_del_codigo(), reales)
    for nombre, ok, evidencia in resultados:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}: {evidencia}")
    correctas = sum(ok for _, ok, _ in resultados)
    print(f"\n{correctas} de {len(resultados)} condiciones cumplidas")
    sys.exit(0 if correctas == len(resultados) else 1)
