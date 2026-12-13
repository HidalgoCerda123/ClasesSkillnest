"""Tabla de casos válidos e inválidos del servicio (Bloque 36).

La misma tabla se ejecuta desde dentro (tests/test_api.py) y desde fuera
(python -m src.cliente_externo). Los CA son los de docs/ficha_diseno_funcional.md.

Cada caso: id, descripcion, metodo, ruta, estado (código esperado), contiene
(texto que debe venir en la respuesta) y, si envía cuerpo, json o contenido.
"""


def _caso(id, descripcion, metodo, ruta, estado, contiene, **cuerpo):
    return {"id": id, "descripcion": descripcion, "metodo": metodo, "ruta": ruta,
            "estado": estado, "contiene": contiene, **cuerpo}


CASOS = [
    _caso("V-01", "CA-03: ticket T-1001 con su historial", "GET",
          "/tickets/T-1001?incluir_historial=true", 200, "asignado a soporte técnico"),
    _caso("V-02", "CA-07: reembolso a 20 días (80 %)", "POST", "/reembolsos/calculos",
          200, "$40000", json={"precio": 50000, "dias_desde_compra": 20}),
    _caso("V-03", "CA-01: clasificar una pregunta (usa el modelo)", "POST", "/clasificaciones",
          200, '"pregunta"', json={"mensaje": "¿Dónde descargo la factura de mi último pedido?"}),
    _caso("V-04", "CA-05: pregunta cubierta por la documentación (usa el modelo)", "POST",
          "/consultas", 200, "reintentos.md",
          json={"pregunta": "¿Cuántas veces se reintenta una llamada?"}),
    _caso("I-01", "Falta el campo obligatorio", "POST", "/clasificaciones",
          422, "Escribe el mensaje", json={}),
    _caso("I-02", "CA-02: mensaje vacío", "POST", "/clasificaciones",
          422, "Escribe el mensaje", json={"mensaje": ""}),
    _caso("I-03", "Pregunta con solo espacios", "POST", "/consultas",
          422, "Escribe la pregunta", json={"pregunta": "   "}),
    _caso("I-04", "Pregunta de 600 caracteres (máximo 500)", "POST", "/consultas",
          422, "500 caracteres", json={"pregunta": "a" * 600}),
    _caso("I-05", "Tipo equivocado: precio con letras", "POST", "/reembolsos/calculos",
          422, "debe ser un número", json={"precio": "gratis", "dias_desde_compra": 5}),
    _caso("I-06", "Precio negativo", "POST", "/reembolsos/calculos",
          422, "mayor o igual", json={"precio": -1, "dias_desde_compra": 5}),
    _caso("I-07", "JSON cortado", "POST", "/consultas",
          422, "no es un JSON válido", contenido='{"pregunta": "¿Cuántas'),
    _caso("I-08", "Número de ticket mal formado", "GET", "/tickets/ABC",
          422, "formato T-1001"),
    _caso("I-09", "CA-04: ticket inexistente", "GET", "/tickets/T-9999",
          404, "No se encontró ningún ticket"),
    _caso("I-10", "Método no permitido", "GET", "/consultas", 405, "metodo_no_permitido"),
    _caso("I-11", "Ruta inexistente", "GET", "/no-existe", 404, "no_encontrado"),
]


def ejecutar_caso(cliente, caso):
    """Envía el caso y devuelve (ok, estado, cuerpo).

    `cliente` puede ser un TestClient o un httpx2.Client con base_url. Un caso
    de error solo pasa si además viene con el formato común codigo/mensaje."""
    opciones = {}
    if "json" in caso:
        opciones["json"] = caso["json"]
    if "contenido" in caso:
        opciones["content"] = caso["contenido"].encode("utf-8")
        opciones["headers"] = {"Content-Type": "application/json"}
    respuesta = cliente.request(caso["metodo"], caso["ruta"], **opciones)
    try:
        cuerpo = respuesta.json()
    except ValueError:
        cuerpo = respuesta.text
    ok = respuesta.status_code == caso["estado"] and caso["contiene"] in respuesta.text
    if caso["estado"] >= 400:
        ok = ok and isinstance(cuerpo, dict) and set(cuerpo) == {"codigo", "mensaje"}
    return ok, respuesta.status_code, cuerpo
