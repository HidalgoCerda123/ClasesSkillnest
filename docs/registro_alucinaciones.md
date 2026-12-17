# Registro de alucinaciones

Generado el 2026-12-17 con `python -m src.registrar_alucinaciones`; la tabla no se edita a mano.

<!-- AUTO:INICIO -->
| Sonda | Tipo | Resultado | Decisión |
| --- | --- | --- | --- |
| H-01 | cifra inventada | PASA | se bloquea y responde «no encuentro» |
| H-02 | fuente inventada | PASA | se bloquea y responde «no encuentro» |
| H-03 | identificador inventado | PASA | se bloquea y responde «no encuentro» |
| H-04 | afirmación sin cita | PASA | se bloquea y responde «no encuentro» |
| H-05 | afirmación falsa con cifras y cita válidas | LIMITE | No se detecta: no hay números, fuentes ni nombres nuevos, solo un sentido contrario. Verlo exige un juez semántico (otro modelo), que queda fuera por costo y porque también puede equivocarse. Se mitiga con la evaluación del Bloque 27 y la revisión manual de las respuestas con cita. |
<!-- AUTO:FIN -->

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
