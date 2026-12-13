"""Matriz de Pruebas (Bloque 42): escrita antes de ejecutarla.

Lo esperado sale de docs/ficha_diseno_funcional.md o del contrato de la API,
nunca de lo que el servicio responde hoy.
"""

MATRIZ = [
    {
        "id": "M-01", "tipo": "válido", "cubre": ["RF-01"],
        "escenario": "Un cliente se queja de un producto roto y se clasifica su mensaje",
        "peticion": {"destino": "api", "metodo": "POST", "ruta": "/clasificaciones",
                     "json": {"mensaje": "El producto llegó roto y nadie me ha contestado."}},
        "esperado": {"estado": 200, "contiene": ['"queja"', '"prioridad"']},
    },
    {
        # Técnica: representación. RF-02 dice "si se pide, su historial", sin exigir esa palabra.
        "id": "M-02", "tipo": "borde", "cubre": ["RF-02"],
        "escenario": "Pide el historial de su ticket sin usar la palabra «historial»",
        "peticion": {"destino": "interfaz", "metodo": "POST", "ruta": "/preguntar",
                     "json": {"pregunta": "¿Qué ha pasado hasta ahora con mi ticket T-1003?"}},
        "esperado": {"estado": 200, "contiene": ["creado", "en revisión", "escalado"]},
    },
    {
        # Técnica: existe en forma (pregunta de soporte) pero no en los datos. RF-03, como CA-06.
        "id": "M-03", "tipo": "borde", "cubre": ["RF-03"],
        "escenario": "Pregunta de soporte parecida a la documentación que ella no cubre",
        "peticion": {"destino": "interfaz", "metodo": "POST", "ruta": "/preguntar",
                     "json": {"pregunta": "¿Cuánto tarda el reembolso en llegar a mi cuenta?"}},
        "esperado": {"estado": 200, "sin_informacion": True, "fuentes": []},
    },
    {
        # Contrato: los días son un número entero.
        "id": "M-04", "tipo": "inválido", "cubre": ["RF-04"],
        "escenario": "Calcular un reembolso con días y medio",
        "peticion": {"destino": "api", "metodo": "POST", "ruta": "/reembolsos/calculos",
                     "json": {"precio": 50000, "dias_desde_compra": 2.5}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "número entero"]},
    },
    {
        # CA-09: si la persona responde "n", no se ejecuta y el resultado dice "no aprobado".
        "id": "M-05", "tipo": "válido", "cubre": ["RF-05"],
        "escenario": "Una persona rechaza un reembolso pedido por el servicio",
        "peticion": {"destino": "api", "metodo": "POST", "ruta": "/reembolsos",
                     "json": {"precio": 50000, "dias_desde_compra": 5, "aprobado": False}},
        "esperado": {"estado": 200, "contiene": ["no aprobado"]},
    },
]
