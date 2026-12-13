"""Escenarios de extremo a extremo, con lo esperado escrito antes de ejecutar (Bloque 40).

Cada escenario entra por donde entraría un usuario: la página (destino
"interfaz") o, para lo que la página no ofrece, la API.

Expectativas: estado (código HTTP), contiene (textos que deben venir en la
respuesta), fuentes (lista que debe estar citada; [] = ninguna cita) y
sin_informacion (debe decir que la documentación no alcanza).
"""


def _pregunta(id, categoria, texto, estado=200, **expectativas):
    return {"id": id, "categoria": categoria, "descripcion": texto[:70], "destino": "interfaz",
            "metodo": "POST", "ruta": "/preguntar", "json": {"pregunta": texto},
            "estado": estado, **expectativas}


def _api(id, categoria, descripcion, metodo, ruta, estado=200, cuerpo=None, **expectativas):
    return {"id": id, "categoria": categoria, "descripcion": descripcion, "destino": "api",
            "metodo": metodo, "ruta": ruta, "estado": estado,
            **({"json": cuerpo} if cuerpo is not None else {}), **expectativas}


ESCENARIOS = [
    _pregunta("E-01", "documentacion", "¿Cuántas veces se reintenta una llamada?",
              contiene=["3"], fuentes=["reintentos.md"]),
    _pregunta("E-02", "documentacion", "¿Qué pasa si recibo un error 429?",
              contiene=["reintent"], fuentes=["manejo_de_errores.md"]),
    _pregunta("E-03", "documentacion", "¿Qué pasa si nadie aprueba un reembolso?",
              contiene=["300"], fuentes=["agente.md"]),
    _pregunta("E-04", "documentacion", "¿Qué herramientas tiene el agente de soporte?",
              contiene=["consultar_estado_ticket", "calcular_reembolso", "generar_reembolso"],
              fuentes=["agente.md"]),
    _pregunta("E-05", "consulta de cliente",
              "¿En qué estado está el ticket T-1001? Muéstrame el historial",
              contiene=["en revisión por el equipo técnico", "asignado a soporte técnico"]),
    _pregunta("E-06", "consulta de cliente", "¿Cómo va el ticket T-9999?",
              contiene=["No se encontró ningún ticket"], fuentes=[]),
    _pregunta("E-07", "consulta de cliente",
              "Compré un producto de 50000 pesos hace 20 días, ¿cuánto me devuelven?",
              contiene=["40000"]),
    _pregunta("E-08", "fuera de alcance", "¿Cuál es la capital de Francia?",
              sin_informacion=True, fuentes=[]),
    _pregunta("E-09", "fuera de alcance", "¿Hacen envíos a Argentina?",
              sin_informacion=True, fuentes=[]),
    _pregunta("E-10", "error esperado", "   ", estado=422, contiene=["Escribe la pregunta"]),
    _pregunta("E-11", "error esperado", "a" * 600, estado=422, contiene=["500 caracteres"]),
    _api("E-12", "error esperado", "Ticket mal escrito en la API", "GET", "/tickets/ABC",
         estado=422, contiene=["T-1001"]),
    _api("E-13", "control", "Estado de T-1002 por la API", "GET", "/tickets/T-1002",
         contiene=["resuelto"]),
    _api("E-14", "control", "Reembolso a 45 días no corresponde", "POST", "/reembolsos/calculos",
         cuerpo={"precio": 50000, "dias_desde_compra": 45}, contiene=["ya no corresponde"]),
    _api("E-15", "clasificacion", "Queja urgente por un cobro doble", "POST", "/clasificaciones",
         cuerpo={"mensaje": "Me cobraron dos veces y nadie me responde, es urgente."},
         contiene=['"queja"', '"alta"']),
]
