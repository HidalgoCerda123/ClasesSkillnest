"""Genera docs/registro_alucinaciones.md a partir de las sondas H-01..H-05 (Bloque 43).

La tabla entre AUTO:INICIO y AUTO:FIN la escribe este script. Lo de abajo es
manual y se conserva al volver a generar.
Uso (desde la raíz del repo): python -m src.registrar_alucinaciones
"""

from datetime import datetime
from pathlib import Path

from src.alucinaciones import SONDAS
from src.registrar_ejecucion import FIN, INICIO
from src.verificar_mitigaciones import verificar

REGISTRO = Path("docs/registro_alucinaciones.md")

MANUAL = """

## Estado de partida

Antes de activar la comprobación en `src/servicio/cadena.py`, las cuatro sondas detectables fallaban: el servicio entregaba tal cual la cifra inventada (H-01), la fuente inventada (H-02), la función inventada (H-03) y la afirmación sin cita (H-04). H-05 ya estaba declarada como límite.

## Formas de detección

| Forma | ¿Se automatiza? | Uso aquí |
| --- | --- | --- |
| Reglas sobre la respuesta y el contexto (cifras, citas, nombres) | Sí | Activa en la salida de la cadena |
| Otro modelo que juzgue si la respuesta se apoya en el contexto | Sí, pero cuesta y también se equivoca | No se usa |
| Revisión manual de una muestra de respuestas con cita | No | Evaluación del Bloque 27 y revisión de los casos bajos |

## Lo que el detector no ve

- **Una afirmación falsa con cifras, fuentes y nombres del contexto** (H-05): «hasta 3 veces y nunca hay espera», cuando la espera existe. Decisión: se acepta y se vigila con la evaluación y la revisión manual.
- **Números escritos con letras** («siete veces»): no se comparan con el contexto. Decisión: aceptado por ahora; sería la siguiente regla.
- **Falsos positivos:** una respuesta correcta que calcule una cifra que no está literal en el contexto se sustituye por «no encuentro». Es la dirección segura. Los cálculos de montos de reembolso no pasan por aquí: salen de los datos.
"""


def tabla() -> str:
    decisiones = {s["id"]: s["decision"] for s in SONDAS}
    filas = ["| Sonda | Tipo | Resultado | Decisión |", "| --- | --- | --- | --- |"]
    for id, resultado, detalle in verificar(prefijo="H-"):
        tipo = detalle.split(" -> ")[0]
        filas.append(f"| {id} | {tipo} | {resultado} | {decisiones[id] or 'se bloquea y responde «no encuentro»'} |")
    return "\n".join(filas)


if __name__ == "__main__":
    anterior = REGISTRO.read_text(encoding="utf-8") if REGISTRO.is_file() else ""
    manual = anterior.split(FIN, 1)[1] if FIN in anterior else MANUAL
    REGISTRO.write_text(
        f"# Registro de alucinaciones\n\nGenerado el {datetime.now():%Y-%m-%d} con "
        f"`python -m src.registrar_alucinaciones`; la tabla no se edita a mano.\n\n"
        f"{INICIO}\n{tabla()}\n{FIN}{manual}", encoding="utf-8")
    print(f"Escrito {REGISTRO}")
