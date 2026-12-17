"""Evidencia ejecutable de dos riesgos de la matriz (Bloque 43)."""

import json
import logging
from pathlib import Path

from fastapi.testclient import TestClient

from src.dobles import ModeloAlucinador, RetrieverFalso, fragmento
from src.servicio import logica
from src.servicio.main import app


def test_un_f1_bajo_no_significa_respuesta_incorrecta_y_la_revision_es_manual():
    # Datos ya revisados a mano. (No se importa src.presicion: ese script llama al modelo al importarse.)
    casos = json.loads(Path("docs/revision_manual.json").read_text(encoding="utf-8"))
    correctas_con_f1_bajo = [c for c in casos if c["f1"] < 0.4 and c["correccion_factual"] == "si"]
    assert len(correctas_con_f1_bajo) >= 3
    assert "revisar a mano" in Path("docs/limites_metricas.md").read_text(encoding="utf-8").lower()


def test_la_api_no_registra_el_texto_de_la_pregunta(monkeypatch, caplog):
    monkeypatch.setattr(logica, "_modelo", ModeloAlucinador("Hasta 3 veces [1]."))
    monkeypatch.setattr(logica, "_retriever", RetrieverFalso([fragmento("Hasta 3 veces.", "r.md")]))
    pregunta = "Soy Maria Perez, mi correo es maria@example.com: ¿cuántas veces se reintenta?"
    with caplog.at_level(logging.DEBUG):
        r = TestClient(app).post("/consultas", json={"pregunta": pregunta})
    assert r.status_code == 200
    assert "maria@example.com" not in caplog.text and "Maria Perez" not in caplog.text
