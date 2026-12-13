import pytest
from fastapi.testclient import TestClient

from src.servicio import logica
from src.servicio.main import app

cliente = TestClient(app)


def test_arranca_y_muestra_docs_sin_clave_de_api(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert cliente.get("/salud").json()["estado"] == "ok"
    assert cliente.get("/docs").status_code == 200
    assert logica._modelo is None or logica._modelo  # no se exige crearlo al importar


def test_openapi_agrupa_los_endpoints_por_tag():
    rutas = cliente.get("/openapi.json").json()["paths"]
    etiquetas = {ruta: [op["tags"][0] for op in ops.values()] for ruta, ops in rutas.items()}
    assert etiquetas["/salud"] == ["sistema"]
    assert etiquetas["/consultas"] == ["consultas"]
    assert etiquetas["/tickets/{numero_ticket}"] == ["tickets"]


def test_ticket_con_historial_y_sin_el():
    con = cliente.get("/tickets/t-1001", params={"incluir_historial": True}).json()
    assert con["numero_ticket"] == "T-1001"
    assert con["historial"] == ["creado", "asignado a soporte técnico", "en revisión"]
    assert cliente.get("/tickets/T-1001").json()["historial"] is None


def test_ticket_inexistente_da_404_sin_estado():
    r = cliente.get("/tickets/T-9999")
    assert r.status_code == 404 and "estado" not in r.text
    assert "No se encontró ningún ticket" in r.json()["mensaje"]


@pytest.mark.parametrize("dias,monto,corresponde", [(5, 50000, True), (10, 50000, True), (11, 40000, True), (30, 40000, True), (31, 0, False)])
def test_reembolso_segun_los_dias(dias, monto, corresponde):
    r = cliente.post("/reembolsos/calculos", json={"precio": 50000, "dias_desde_compra": dias}).json()
    assert r["monto"] == monto and r["corresponde"] is corresponde


def test_reembolso_rechaza_valores_negativos():
    assert cliente.post("/reembolsos/calculos", json={"precio": -1, "dias_desde_compra": 5}).status_code == 422


def test_mensaje_y_pregunta_vacios_dan_422_con_mensaje_claro():
    r = cliente.post("/clasificaciones", json={"mensaje": "   "})
    assert r.status_code == 422 and "Escribe el mensaje" in r.json()["mensaje"]
    r = cliente.post("/consultas", json={"pregunta": ""})
    assert r.status_code == 422 and "Escribe la pregunta" in r.json()["mensaje"]


def test_consulta_devuelve_respuesta_y_fuentes(monkeypatch):
    monkeypatch.setattr(logica, "responder", lambda pregunta: ("hasta 3 veces [1]", ["reintentos.md"]))
    r = cliente.post("/consultas", json={"pregunta": "¿Cuántas veces?"})
    assert r.json() == {"respuesta": "hasta 3 veces [1]", "fuentes": ["reintentos.md"]}


def test_clasificacion_valida_y_error_502_si_la_salida_es_invalida(monkeypatch):
    monkeypatch.setattr(logica, "clasificar", lambda m: {"categoria": "queja", "prioridad": "alta"})
    assert cliente.post("/clasificaciones", json={"mensaje": "x"}).json() == {"categoria": "queja", "prioridad": "alta"}

    def falla(mensaje):
        raise logica.SalidaInvalida("La salida no es JSON válido.")

    monkeypatch.setattr(logica, "clasificar", falla)
    r = cliente.post("/clasificaciones", json={"mensaje": "x"})
    assert r.status_code == 502 and "JSON" in r.json()["mensaje"]


def test_extraer_clasificacion_quita_el_bloque_de_codigo():
    salida = '```json\n{"categoria": "pregunta", "prioridad": "baja"}\n```'
    assert logica.extraer_clasificacion(salida) == {"categoria": "pregunta", "prioridad": "baja"}
    assert logica.extraer_clasificacion('{"categoria": "queja", "prioridad": "alta"}')["categoria"] == "queja"


@pytest.mark.parametrize("salida", [
    "no es json",
    '{"categoria": "pregunta"}',
    '{"categoria": "pregunta", "prioridad": "baja", "extra": 1}',
    '{"categoria": "reclamo", "prioridad": "baja"}',
    "[1, 2]",
])
def test_extraer_clasificacion_rechaza_salidas_invalidas(salida):
    with pytest.raises(logica.SalidaInvalida):
        logica.extraer_clasificacion(salida)


def test_fuentes_citadas_solo_las_usadas_y_sin_repetir():
    citas = {1: "a.md", 2: "b.md", 3: "a.md"}
    assert logica.fuentes_citadas("dato [2] y otro [2] más [3]", citas) == ["b.md", "a.md"]
    assert logica.fuentes_citadas("El contexto no alcanza.", citas) == []
    assert logica.fuentes_citadas("cita inventada [9]", citas) == []


def test_todos_los_campos_de_los_esquemas_tienen_descripcion():
    from src.servicio import esquemas

    for nombre in ("Consulta", "Respuesta", "MensajeCliente", "Clasificacion", "EstadoTicket",
                   "SolicitudReembolso", "CalculoReembolso", "ErrorRespuesta"):
        for campo, info in getattr(esquemas, nombre).model_fields.items():
            assert info.description, f"{nombre}.{campo}"


def test_error_interno_no_filtra_detalles(monkeypatch, caplog):
    def falla(pregunta):
        raise RuntimeError("clave secreta en C:/ruta/interna")

    monkeypatch.setattr(logica, "responder", falla)
    r = TestClient(app, raise_server_exceptions=False).post("/consultas", json={"pregunta": "hola"})
    assert r.status_code == 500 and r.json()["codigo"] == "error_interno"
    assert "secreta" not in r.text
    assert "clave secreta" in caplog.text  # el detalle sí queda en el registro del servidor


def test_405_conserva_la_cabecera_allow():
    r = cliente.get("/consultas")
    assert r.status_code == 405 and r.headers["allow"] == "POST"


def test_openapi_documenta_los_errores_con_el_formato_comun():
    rutas = cliente.get("/openapi.json").json()["paths"]
    for ruta, operaciones in rutas.items():
        for operacion in operaciones.values():
            for estado, respuesta in operacion["responses"].items():
                if int(estado) >= 400:
                    esquema = respuesta["content"]["application/json"]["schema"]["$ref"]
                    assert esquema.endswith("/ErrorRespuesta"), (ruta, estado)


@pytest.mark.parametrize("ruta,cuerpo", [("/consultas", {"pregunta": "hola"}),
                                         ("/clasificaciones", {"mensaje": "hola"})])
def test_sin_clave_responde_503_y_salud_lo_avisa(monkeypatch, ruta, cuerpo):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr(logica, "_modelo", None)
    monkeypatch.setattr(logica, "_retriever", None)
    r = cliente.post(ruta, json=cuerpo)
    assert r.status_code == 503 and r.json()["codigo"] == "modelo_no_configurado"
    assert cliente.get("/salud").json()["modelo_configurado"] is False


def test_salud_muestra_el_entorno_sin_mostrar_la_clave(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa-de-prueba")
    monkeypatch.setenv("ENTORNO", "pruebas")
    r = cliente.get("/salud")
    assert r.json() == {"estado": "ok", "entorno": "pruebas", "modelo_configurado": True}
    assert "clave-falsa" not in r.text


def test_cuerpo_que_no_es_utf8_da_un_error_en_espanol():
    r = cliente.post("/consultas", content=b'{"pregunta": "\xbfhola?"}',
                     headers={"Content-Type": "application/json"})
    assert r.status_code == 400 and r.json()["codigo"] == "cuerpo_ilegible"
    assert "UTF-8" in r.json()["mensaje"]
