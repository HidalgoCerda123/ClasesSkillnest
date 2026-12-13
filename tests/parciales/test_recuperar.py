from langchain_core.documents import Document

from src.servicio.cadena import recuperar


class RetrieverFalso:
    def __init__(self, fragmentos):
        self.fragmentos, self.preguntas = fragmentos, []

    def invoke(self, pregunta):
        self.preguntas.append(pregunta)
        return self.fragmentos


FRAGMENTO = Document(page_content="Se reintenta 3 veces.", metadata={"fuente": "reintentos.md"})


def test_devuelve_lo_que_encuentra_el_retriever_y_le_pasa_la_pregunta_limpia():
    retriever = RetrieverFalso([FRAGMENTO])
    assert recuperar(retriever, "  ¿Cuántas veces?  ") == [FRAGMENTO]
    assert retriever.preguntas == ["¿Cuántas veces?"]


def test_limite_una_pregunta_en_blanco_no_busca():
    retriever = RetrieverFalso([FRAGMENTO])
    assert recuperar(retriever, "   ") == []
    assert retriever.preguntas == []


def test_contrato_siempre_una_lista_de_fragmentos_con_texto_y_fuente():
    for encontrados in ([FRAGMENTO], [], (FRAGMENTO,)):
        salida = recuperar(RetrieverFalso(encontrados), "hola")
        assert isinstance(salida, list)
        for fragmento in salida:
            assert isinstance(fragmento.page_content, str)
            assert isinstance(fragmento.metadata["fuente"], str)
