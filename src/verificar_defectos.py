"""Introduce un defecto en una copia del proyecto y dice si una prueba lo detecta (Bloque 39).

Uso (desde la raíz del repo):
    python -m src.verificar_defectos              # todos
    python -m src.verificar_defectos empaquetar   # uno
El proyecto real no se modifica. Código 0 solo si se detectan todos.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# componente: (archivo, texto correcto, texto con el defecto)
DEFECTOS = {
    "recuperar": ("src/servicio/cadena.py",
                  "if not pregunta.strip():", "if not pregunta:"),
    "construir_prompt": ("src/recuperacion.py",
                         "enumerate(chunks, start=1)", "enumerate(chunks, start=0)"),
    "generar": ("src/servicio/cadena.py",
                "return modelo.invoke(prompt).text.strip()",
                "return modelo.invoke(prompt).content"),
    "empaquetar": ("src/servicio/cadena.py",
                   '{"respuesta": texto, "fuentes"', '{"texto": texto, "fuentes"'),
    "config": ("src/servicio/config.py",
               'or "desarrollo"', 'or "produccion"'),
    "tickets": ("src/servicio/logica.py",
                "numero = numero_ticket.strip().upper()", "numero = numero_ticket"),
    "reembolso": ("src/agente_con_herramientas.py",
                  "dias_desde_compra <= 10:", "dias_desde_compra < 10:"),
    "consultas_directas": ("src/servicio/logica.py",
                           'r"historial|pasos|', 'r"pasos|'),
    "fundamentacion": ("src/servicio/fundamentacion.py",
                       "if c not in conocidas]", "if False and c not in conocidas]"),
    "seguridad": ("src/servicio/seguridad.py",
                  'return CORREO.sub("[correo oculto]", texto), ["correo oculto"]', "return texto, []"),
    "corpus": ("src/indexar_corpus.py",
               "La tercera herramienta del agente, ", ""),
}


def copiar_proyecto(destino: Path) -> None:
    """Solo código y pruebas: sin .env, vectorstore ni entorno virtual."""
    ignorar = shutil.ignore_patterns("__pycache__")
    for carpeta in ("src", "tests"):
        shutil.copytree(carpeta, destino / carpeta, ignore=ignorar)
    shutil.copy("pytest.ini", destino)


def pasan(raiz: Path, componente: str, entorno: dict | None = None) -> bool:
    proceso = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         f"tests/parciales/test_{componente}.py"],
        cwd=raiz, env=entorno, capture_output=True)
    return proceso.returncode == 0


def detectado(componente: str) -> bool:
    archivo, correcto, defectuoso = DEFECTOS[componente]
    with tempfile.TemporaryDirectory() as carpeta:
        raiz = Path(carpeta)
        copiar_proyecto(raiz)
        if not pasan(raiz, componente):
            raise RuntimeError(f"las pruebas de {componente} ya fallan sin defecto")
        ruta = raiz / archivo
        texto = ruta.read_text(encoding="utf-8")
        if texto.count(correcto) != 1:
            raise RuntimeError(f"el defecto de {componente} ya no se puede aplicar a {archivo}")
        ruta.write_text(texto.replace(correcto, defectuoso), encoding="utf-8")
        return not pasan(raiz, componente)


if __name__ == "__main__":
    pedidos = sys.argv[1:] or list(DEFECTOS)
    desconocidos = [c for c in pedidos if c not in DEFECTOS]
    if desconocidos:
        sys.exit(f"Componente desconocido: {', '.join(desconocidos)}. Hay: {', '.join(DEFECTOS)}")
    fallos = 0
    for componente in pedidos:
        archivo, correcto, defectuoso = DEFECTOS[componente]
        ok = detectado(componente)
        fallos += not ok
        print(f"[{'DETECTADO' if ok else 'NO DETECTADO'}] {componente} ({archivo}): "
              f"{correcto!r} -> {defectuoso!r}")
    print(f"\n{len(pedidos) - fallos} de {len(pedidos)} defectos detectados")
    sys.exit(1 if fallos else 0)
