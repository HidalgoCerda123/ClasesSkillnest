# Imagen del asistente de soporte (Bloque 37).
# Construir:  docker build -t asistente-soporte .
# Ejecutar:   docker run --rm -p 8000:8000 --env-file .env -v "${PWD}/vectorstore:/app/vectorstore" asistente-soporte
# 3.14 y no 3.11: las versiones fijadas (p. ej. numpy) exigen Python 3.12 o superior.
FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
# Las librerías van antes que el código: cambiar código no las reinstala.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
# vectorstore/ no viaja en la imagen: se monta como volumen al ejecutar.
RUN useradd --create-home --uid 10001 app \
    && mkdir vectorstore && chown app:app vectorstore
USER app
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"
CMD ["uvicorn", "src.servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
