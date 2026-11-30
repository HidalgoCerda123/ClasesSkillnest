from langgraph.types import Command

from src.grafo_supervision import construir_app


def _config(thread_id):
    return {"configurable": {"thread_id": thread_id}}


def _proponer(app, config, huella="abc123"):
    return app.invoke({"huella_nueva": huella, "aprobado": False}, config=config)


def test_se_interrumpe_y_deja_la_peticion_pendiente():
    app, config = construir_app(), _config("t-pendiente")
    resultado = _proponer(app, config)
    assert "__interrupt__" in resultado
    pendiente = app.get_state(config).interrupts[0].value
    assert pendiente == {
        "motivo": "aprobar nueva version de prompt en produccion",
        "huella_propuesta": "abc123",
    }


def test_aprobar_activa_la_version(capsys):
    app, config = construir_app(), _config("t-aprobado")
    _proponer(app, config)
    app.invoke(Command(resume=True), config=config)
    assert "version abc123 activada" in capsys.readouterr().out
    assert app.get_state(config).values["aprobado"] is True


def test_rechazar_mantiene_la_anterior_en_otro_hilo(capsys):
    app = construir_app()
    _proponer(app, _config("t-uno"))
    app.invoke(Command(resume=True), config=_config("t-uno"))
    capsys.readouterr()

    _proponer(app, _config("t-dos"))
    app.invoke(Command(resume=False), config=_config("t-dos"))
    assert "rechazada, se mantiene la anterior" in capsys.readouterr().out
    assert app.get_state(_config("t-dos")).values["aprobado"] is False


def test_un_hilo_terminado_ignora_un_resume_posterior():
    app, config = construir_app(), _config("t-terminado")
    _proponer(app, config)
    app.invoke(Command(resume=True), config=config)
    app.invoke(Command(resume=False), config=config)  # no cambia la decisión
    estado = app.get_state(config)
    assert estado.next == () and estado.interrupts == ()
    assert estado.values["aprobado"] is True


def test_una_propuesta_nueva_en_el_mismo_hilo_vuelve_a_pedir_aprobacion():
    app, config = construir_app(), _config("t-reuso")
    _proponer(app, config)
    app.invoke(Command(resume=True), config=config)
    assert "__interrupt__" in _proponer(app, config, huella="otra999")
