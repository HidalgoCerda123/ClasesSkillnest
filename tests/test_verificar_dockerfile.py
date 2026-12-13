from pathlib import Path

import pytest

from src.verificar_dockerfile import revisar

DOCKERFILE = Path("Dockerfile").read_text(encoding="utf-8")
DOCKERIGNORE = Path(".dockerignore").read_text(encoding="utf-8")


def fallan(dockerfile=DOCKERFILE, dockerignore=DOCKERIGNORE):
    return [regla for regla, ok in revisar(dockerfile, dockerignore) if not ok]


def test_el_dockerfile_del_repo_cumple_las_siete_reglas():
    assert len(revisar(DOCKERFILE, DOCKERIGNORE)) == 7 and fallan() == []


@pytest.mark.parametrize("viejo,nuevo", [
    ("python:3.14-slim", "python:latest"),
    ("COPY requirements.txt .", "COPY . ."),
    ('"0.0.0.0"', '"127.0.0.1"'),
    ("USER app", "USER root"),
    ("HEALTHCHECK", "# HEALTHCHECK"),
    ("PYTHONUNBUFFERED=1", "PYTHONUNBUFFERED=1 GEMINI_API_KEY=abc"),
])
def test_cada_error_hace_fallar_una_regla(viejo, nuevo):
    assert viejo in DOCKERFILE
    assert len(fallan(DOCKERFILE.replace(viejo, nuevo, 1))) == 1


def test_dockerignore_sin_env_falla():
    assert len(fallan(dockerignore=".git\n.venv\n")) == 1
