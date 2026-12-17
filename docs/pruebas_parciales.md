# Plan de pruebas parciales

Cada componente se prueba solo, sin red, clave, índice ni Docker, antes de probar la cadena completa. Los niveles se ejecutan en este orden:

1. **Parciales:** `pytest tests/parciales`
2. **Servicio por dentro**, con el modelo simulado: `pytest`
3. **Solución levantada:** `docker compose up -d --build --wait` y `python -m src.verificar_stack`

Cada archivo tiene pruebas de comportamiento, de caso límite y de contrato. Los defectos de la tabla se introducen en una copia del proyecto con `python -m src.verificar_defectos`.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
| --- | --- | --- | --- | --- | --- | --- |
| recuperar | retriever y pregunta | lista de fragmentos | retriever falso | `tests/parciales/test_recuperar.py` | Buscar aunque la pregunta sean solo espacios | sí |
| construir_prompt | pregunta y fragmentos | prompt y mapa de citas | ninguno (fragmentos fijos) | `tests/parciales/test_construir_prompt.py` | Numerar las citas desde 0 | sí |
| generar | modelo y prompt | texto | modelo falso | `tests/parciales/test_generar.py` | Devolver `content` (bloques) en vez de texto | sí |
| empaquetar | texto y mapa de citas | `respuesta` y `fuentes` | ninguno | `tests/parciales/test_empaquetar.py` | Cambiar la clave `respuesta` por `texto` | sí |
| config | variables de entorno | entorno y clave | `monkeypatch` con valores falsos | `tests/parciales/test_config.py` | Entorno por omisión `produccion` | sí |
| tickets | número y si se pide historial | estado o `None` | ninguno (datos de ejemplo) | `tests/parciales/test_tickets.py` | No normalizar mayúsculas ni espacios | sí |
| reembolso | precio y días | porcentaje, monto y mensaje | ninguno | `tests/parciales/test_reembolso.py` | El día 10 ya no devuelve el 100 % | sí |
| consultas_directas | pregunta | texto desde los datos o `None` | ninguno (datos de ejemplo) | `tests/parciales/test_consultas_directas.py` | No mostrar el historial cuando se pide «historial» | sí |
| fundamentacion | respuesta, contexto y citas | lista de problemas (vacía si está fundamentada) | ninguno | `tests/parciales/test_fundamentacion.py` | Dejar pasar una cifra que no está en el contexto | sí |
| seguridad | fragmentos o respuesta y claves | fragmentos limpios o texto seguro con motivos | ninguno | `tests/parciales/test_seguridad.py` | No ocultar los correos | sí |
| corpus | documentos de ejemplo | fragmentos con su fuente | ninguno | `tests/parciales/test_corpus.py` | El fragmento de `generar_reembolso` pierde su contexto | sí |

## Hallazgo

Al escribir el caso límite de `empaquetar` apareció un defecto real: una cita agrupada como `[1, 2]` no contaba, y la respuesta salía sin fuentes. Se corrigió en `src/servicio/cadena.py` y queda cubierto por `test_limite_cita_agrupada_cuenta_cada_numero`.
