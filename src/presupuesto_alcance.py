"""Acota el alcance del proyecto a las horas disponibles (Bloque 33).

Cada funcionalidad tiene horas, capa, prioridad (1 = imprescindible) y si usa
tecnología nueva para mí (en ese caso las horas se multiplican por
FACTOR_NOVEDAD). Primero se reserva tiempo para pruebas, documentación y
defensa; con lo que queda se acepta por prioridad hasta agotar el presupuesto.

Uso: python -m src.presupuesto_alcance
"""

# SUPUESTO a confirmar: horas totales que realmente tengo hasta la entrega.
HORAS_DISPONIBLES = 50
RESERVAS = {"pruebas": 6, "documentación": 4, "defensa": 3, "imprevistos": 4}
FACTOR_NOVEDAD = 1.5  # tecnología que todavía no he usado: se calcula con 50 % más

CAPAS_OBLIGATORIAS = {
    "recuperacion", "generacion", "agente", "supervision", "exposicion", "empaquetado",
}

# (id, descripción, horas, capa, prioridad, novedad)
FUNCIONALIDADES = [
    ("RF-01", "Clasificar mensaje y asignar prioridad en JSON válido", 4, "generacion", 1, False),
    ("RF-02", "Consultar estado e historial de un ticket", 2, "agente", 1, False),
    ("RF-03", "Responder con la documentación citando la fuente", 3, "recuperacion", 1, False),
    ("RF-04", "Calcular el monto de un reembolso", 1, "agente", 1, False),
    ("RF-05", "Ejecutar reembolso solo con aprobación humana", 4, "supervision", 1, True),
    ("T-01", "Exponer el flujo como API HTTP", 6, "exposicion", 1, True),
    ("T-02", "Empaquetar en un contenedor Docker", 5, "empaquetado", 1, True),
    ("RF-06", "Trazas sin datos personales y registro de consumo", 3, "observabilidad", 2, False),
    ("RF-07", "Avisar por correo cuando cambia el estado de un ticket", 6, "integracion", 3, True),
]


def horas_reales(horas: float, novedad: bool) -> float:
    return horas * FACTOR_NOVEDAD if novedad else horas


def planificar(funcionalidades=FUNCIONALIDADES, horas_disponibles=HORAS_DISPONIBLES,
               reservas=RESERVAS) -> dict:
    """Acepta por prioridad (y orden de lista) mientras quepa en el presupuesto."""
    presupuesto = horas_disponibles - sum(reservas.values())
    incluidas, excluidas, usadas = [], [], 0.0
    for fila in sorted(funcionalidades, key=lambda f: f[4]):
        id_, descripcion, horas, capa, prioridad, novedad = fila
        costo = horas_reales(horas, novedad)
        if usadas + costo <= presupuesto:
            incluidas.append((id_, descripcion, costo, capa, prioridad))
            usadas += costo
        else:
            excluidas.append((id_, descripcion, costo, capa, prioridad))
    capas_cubiertas = {f[3] for f in incluidas}
    return {
        "presupuesto": presupuesto,
        "usadas": usadas,
        "incluidas": incluidas,
        "excluidas": excluidas,
        "capas_sin_cubrir": sorted(CAPAS_OBLIGATORIAS - capas_cubiertas),
    }


def imprimir_plan(plan: dict) -> None:
    reservado = sum(RESERVAS.values())
    print(f"Horas disponibles: {HORAS_DISPONIBLES} | reservadas: {reservado} "
          f"({', '.join(f'{k} {v}' for k, v in RESERVAS.items())}) | para funcionalidades: {plan['presupuesto']}")
    print("\nIncluidas:")
    for id_, descripcion, costo, capa, prioridad in plan["incluidas"]:
        print(f"  {id_:<6} P{prioridad} {costo:>5.1f} h  [{capa}] {descripcion}")
    print(f"  Total: {plan['usadas']:.1f} h de {plan['presupuesto']} h")
    print("\nNo caben:")
    for id_, descripcion, costo, capa, prioridad in plan["excluidas"]:
        print(f"  {id_:<6} P{prioridad} {costo:>5.1f} h  [{capa}] {descripcion}")
    if plan["capas_sin_cubrir"]:
        print(f"\nAVISO: capas obligatorias sin cubrir: {', '.join(plan['capas_sin_cubrir'])}")
    else:
        print("\nTodas las capas obligatorias están cubiertas.")


if __name__ == "__main__":
    imprimir_plan(planificar())
