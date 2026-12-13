"""El corpus: cada fragmento debe entenderse por sí solo al recuperarlo."""

from src.indexar_corpus import CORPUS, TAMANO_CHUNK, crear_chunks


def fragmentos_con(texto):
    return [c for c in crear_chunks() if texto in c.page_content]


def test_el_fragmento_de_generar_reembolso_dice_que_es_herramienta_del_agente():
    [fragmento] = fragmentos_con("generar_reembolso")
    assert "herramienta del agente" in fragmento.page_content


def test_limite_ese_fragmento_conserva_el_plazo_de_aprobacion():
    [fragmento] = fragmentos_con("generar_reembolso")
    assert "300 segundos" in fragmento.page_content


def test_contrato_fragmentos_con_fuente_y_dentro_del_tamano():
    fragmentos = crear_chunks()
    assert {c.metadata["fuente"] for c in fragmentos} == {f"{nombre}.md" for nombre in CORPUS}
    assert all(c.page_content and len(c.page_content) <= TAMANO_CHUNK for c in fragmentos)
