from src.registro_prompts import (
    INSTRUCCION_ANTI_INYECCION,
    RegistroDePrompts,
    construir_registro_real,
    diff_versiones,
    huella_prompt,
)


def test_huella_estable_corta_y_sensible_al_cambio():
    assert huella_prompt("hola") == huella_prompt("hola")
    assert len(huella_prompt("hola")) == 12
    assert huella_prompt("hola") != huella_prompt("hola.")


def test_registrar_guarda_los_campos_y_ultima_devuelve_la_mas_reciente():
    registro = RegistroDePrompts()
    registro.registrar("p", "uno", autor="a", nota="v1")
    v2 = registro.registrar("p", "dos", autor="a", nota="v2")
    assert registro.ultima("p") == v2
    assert set(v2) == {"nombre", "huella", "texto", "autor", "fecha", "nota"}
    assert len(registro.versiones("p")) == 2


def test_el_diff_muestra_solo_el_cambio():
    v1, v2 = construir_registro_real().versiones("rag_respuesta")
    assert v1["huella"] != v2["huella"]
    agregadas = [l[1:] for l in diff_versiones(v1, v2) if l.startswith("+")]
    quitadas = [l for l in diff_versiones(v1, v2) if l.startswith("-")]
    assert agregadas == INSTRUCCION_ANTI_INYECCION.split()
    assert quitadas == []
