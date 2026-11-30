"""Crea el esqueleto de docs/ficha_diseno_funcional.md (Bloque 33).

Las secciones 1 a 3 llevan marcas [COMPLETAR: ...]; las 4 y 5 se completan en
el Bloque 34 y llevan [PENDIENTE: ...]. No sobrescribe una ficha existente.

Uso (desde la raíz del repo): python -m src.crear_ficha
"""

import os

RUTA_FICHA = "docs/ficha_diseno_funcional.md"

ESQUELETO = """# Ficha de diseño funcional

## 1. Problema de negocio

[COMPLETAR: 3 a 5 frases: quién tiene el problema, qué pasa hoy, cuánto cuesta (usa la palabra "estimación" si lo es) y qué resultado se espera. Sin nombrar la solución.]

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: [COMPLETAR: qué debe hacer el sistema]
- RF-02: [COMPLETAR]
- RF-03: [COMPLETAR]

### Requerimientos no funcionales

- RNF-01: [COMPLETAR: qué se mide + cuánto es aceptable + con qué conjunto de prueba]
- RNF-02: [COMPLETAR]

### Alcance

Imprescindible: [COMPLETAR: RF-.., máximo 5]
Deseable: [COMPLETAR: RF-..]
Fuera de alcance: [COMPLETAR: RF-.. (motivo)]

## 3. Arquitectura

- Modelo: [COMPLETAR: una frase]
- Vector store: [COMPLETAR: una frase]
- Orquestación: [COMPLETAR: una frase]
- Exposición: [COMPLETAR: una frase]
- Empaquetado: [COMPLETAR: una frase]

![Diagrama de arquitectura](diagrama_arquitectura.png)

## 4. Criterios de aceptación

[PENDIENTE: se completa en el Bloque 34]

## 5. Plan por hitos

[PENDIENTE: se completa en el Bloque 34]
"""


def crear_ficha(ruta: str = RUTA_FICHA) -> bool:
    """Devuelve True si creó la ficha; False si ya existía (no la toca)."""
    if os.path.exists(ruta):
        print(f"{ruta} ya existe: no se sobrescribe.")
        return False
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(ESQUELETO)
    print(f"Ficha creada en {ruta}")
    return True


if __name__ == "__main__":
    crear_ficha()
