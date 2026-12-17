from src.servicio.fundamentacion import comprobar

CONTEXTO = "La función con_reintento ejecuta una llamada hasta 3 veces. La espera máxima es de 30 segundos."
CITAS = {1: "reintentos.md", 2: "limites.md"}


def problemas(texto):
    return comprobar(texto, CONTEXTO, CITAS)


def test_una_respuesta_fundamentada_no_tiene_problemas():
    assert problemas("Hasta 3 veces [1], con un máximo de 30 segundos [2].") == []


def test_detecta_cifra_fuente_nombre_y_falta_de_cita():
    assert any("cifra" in p for p in problemas("Hasta 7 veces [1]."))
    assert any("fuente" in p for p in problemas("Hasta 3 veces [5]."))
    assert any("nombre" in p for p in problemas("La función reintentar_todo [1] reintenta 3 veces."))
    assert any("sin cita" in p for p in problemas("Hasta 3 veces."))


def test_limite_cita_agrupada_marcadores_de_lista_y_rechazos():
    assert problemas("Hasta 3 veces [1, 2].") == []
    assert problemas("Hay:\n1. con_reintento [1]\n2. otra cosa con 30 segundos [2]") == []
    assert problemas("El contexto no alcanza para el ticket T-9999 ni para 500 casos.") == []


def test_contrato_lista_de_textos_y_no_cambia_con_el_orden_de_las_citas():
    for texto in ("", "x", "Hasta 3 veces [1]."):
        resultado = problemas(texto)
        assert isinstance(resultado, list) and all(isinstance(p, str) for p in resultado)
    assert problemas("[2] y [1] con 3 y 30") == problemas("[1] y [2] con 30 y 3")
