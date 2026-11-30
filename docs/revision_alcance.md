# Revisión del alcance
Revisor: Ignacio Hidalgo (autorrevisión)
Fecha: 2026-11-29
- Hallazgo 1: El presupuesto de horas del bloque 33 no tenía margen de imprevistos: con el margen de 4 h que exige el plan, las 48,5 h planificadas superaban el tope de 46 h.
  Decisión: aceptado — se agregó "imprevistos: 4" a las reservas de `src/presupuesto_alcance.py` y el RF-06 salió del plan (queda como deseable).
- Hallazgo 2: El RNF-03 (formato JSON) hoy está en 7 de 20 (35 %), lejos del 95 % pedido, así que el CA-12 todavía no se cumple.
  Decisión: aceptado — el hito H1 queda primero en el orden porque desbloquea ese criterio y es el de mayor riesgo.
- Hallazgo 3: Los 40 mensajes por día, los 6 minutos por mensaje y las 50 horas disponibles son supuestos sin confirmar, y de ellos dependen el problema de negocio y el alcance.
  Decisión: aplazado — se confirman con datos reales antes de la defensa y, si las horas bajan, se revisa qué requerimiento imprescindible pasa a deseable.
- Acierto: Cada requerimiento imprescindible y cada RNF tiene al menos un criterio con valores concretos, y cada hito dice qué criterio lo comprueba.

Nota: es una autorrevisión hecha el mismo día que el plan. Falta releerla después de al menos un día y, si es posible, pasársela a un par del programa.
