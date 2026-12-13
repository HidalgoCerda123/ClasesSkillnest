"""Preguntas que se resuelven con datos, sin pasar por la documentación."""

from src.servicio.logica import responder_directo


def test_pregunta_por_un_ticket_con_historial():
    texto = responder_directo("¿En qué estado está el ticket t-1001? Muéstrame el historial")
    assert "en revisión por el equipo técnico" in texto
    assert "asignado a soporte técnico" in texto


def test_limite_ticket_inexistente_no_inventa_estado():
    assert responder_directo("¿Cómo va el ticket T-9999?") == (
        "No se encontró ningún ticket con el número T-9999.")


def test_contrato_texto_o_none():
    assert isinstance(responder_directo("¿Cómo va el T-1002?"), str)
    for pregunta in ("¿Cuántas veces se reintenta una llamada?", ""):
        assert responder_directo(pregunta) is None


def test_reembolso_con_precio_y_dias_calcula_el_monto():
    for precio in ("50000 pesos", "50.000 pesos", "$50000"):
        texto = responder_directo(f"Compré algo de {precio} hace 20 días, ¿cuánto me devuelven?")
        assert "$40000" in texto


def test_limite_sin_precio_o_sin_dias_va_a_la_documentacion():
    for pregunta in ("¿Cuánto me devuelven a los 20 días?",
                     "¿Me devuelven los 50000 pesos?",
                     "Pagué 50000 pesos hace 20 días, ¿llegó mi pedido?"):
        assert responder_directo(pregunta) is None


def test_pide_el_historial_con_otras_palabras():
    for pregunta in ("¿Qué ha pasado hasta ahora con mi ticket T-1003?",
                     "Dame el seguimiento del T-1003",
                     "¿Qué pasos se han dado en el T-1003?"):
        assert "creado" in responder_directo(pregunta), pregunta


def test_limite_preguntar_solo_el_estado_no_trae_historial():
    for pregunta in ("¿En qué estado está el ticket T-1003?", "¿Qué pasa con el T-1003?"):
        assert "Historial" not in responder_directo(pregunta), pregunta
