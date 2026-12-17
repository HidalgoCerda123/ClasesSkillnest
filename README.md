# Asistente de soporte

Responde preguntas usando solo la documentación del proyecto (y cita la fuente), clasifica mensajes de clientes, informa el estado de un ticket y calcula reembolsos. Los tickets son datos de ejemplo. Es el proyecto de la Especialización en Desarrollo con IA Generativa (Accenture, Skillnest).

Se compone de dos servicios:

| Servicio | Dirección | Qué es |
| --- | --- | --- |
| `api` | http://localhost:8000/docs | API con FastAPI; `/docs` permite probar cada operación |
| `interfaz` | http://localhost:8080 | Página para hacer preguntas; habla con la `api` |

## Requisitos

- Git.
- Docker con Compose. En Windows o macOS, Docker Desktop **abierto**. Compruébalo con `docker ps` y `docker compose version`.
- Una clave de la API de Gemini propia: https://aistudio.google.com/apikey
- Los puertos 8000 y 8080 libres.

No necesitas instalar Python para arrancar ni para comprobar el servicio.

## Arranque

Todos los comandos se ejecutan desde la carpeta del repositorio.

1. Clona el repositorio y entra en él:

   ```
   git clone https://github.com/HidalgoCerda123/ClasesSkillnest.git
   cd ClasesSkillnest
   ```

2. Crea tu archivo de configuración (en macOS o Linux usa `cp`):

   ```
   copy .env.example .env
   ```

   Abre `.env` y escribe tu clave después de `GEMINI_API_KEY=`, sin comillas.

3. Construye las imágenes (la primera vez tarda unos minutos):

   ```
   docker compose build
   ```

4. Crea el índice de la documentación. Hace falta una sola vez y queda en `vectorstore/`:

   ```
   docker compose run --rm api python -m src.indexar_corpus
   ```

   Debe terminar con `Indexados ... chunks de 7 documentos`. En Linux, antes crea la carpeta y dale permiso de escritura al usuario del contenedor: `mkdir -p vectorstore && sudo chown 10001 vectorstore`.

5. Levanta los dos servicios:

   ```
   docker compose up -d --wait
   ```

## Configuración

| Variable | ¿Secreta? | Si falta |
| --- | --- | --- |
| `GEMINI_API_KEY` | Sí | La `api` arranca, pero preguntar y clasificar responden 503 |
| `ENTORNO` | No | Vale `desarrollo` |

Compose las lee de `.env`. Ese archivo nunca se sube a Git ni se copia a las imágenes. Si las cambias, repite `docker compose up -d --wait`.

## Comprobación

1. `docker compose ps` muestra `api` e `interfaz` como `healthy`.
2. http://localhost:8000/salud responde `{"estado":"ok","entorno":"desarrollo","modelo_configurado":true}`.
3. En http://localhost:8080, pregunta «¿Cuántas veces se reintenta una llamada?». Debe decir que hasta 3 veces y mostrar la fuente `reintentos.md`.
4. http://localhost:8000/tickets/T-1001 responde que el ticket está en revisión; `/tickets/T-9999` responde 404.

## Detener

```
docker compose down
```

El índice en `vectorstore/` se conserva.

## Problemas frecuentes

| Síntoma | Causa y solución |
| --- | --- |
| `port is already allocated` o `address already in use` | Otro programa usa el 8000 o el 8080. Búscalo con `docker ps --filter publish=8000`, `netstat -ano \| findstr :8000` (Windows) o `lsof -i :8000` (macOS, Linux). Ciérralo o cambia el puerto izquierdo en `compose.yaml`. |
| `modelo_configurado` es `false` | Falta la clave en `.env`. Escríbela y repite `docker compose up -d --wait`. |
| La respuesta dice que el contexto no alcanza para todo | El índice está vacío: repite el paso 4. |
| `Cannot connect to the Docker daemon` | Docker Desktop no está abierto. |
| Algo más falla | `docker compose logs api` |

## Desarrollo y pruebas

Requiere Python 3.14.

```
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

`requirements.txt` es lo que necesita el servicio; `requirements-dev.txt` suma las pruebas.

| Comando | Qué comprueba |
| --- | --- |
| `pytest tests/parciales` | Cada componente por separado ([plan](docs/pruebas_parciales.md)) |
| `python -m src.verificar_ejecucion` | Escenarios de extremo a extremo y su [bitácora](docs/bitacora_ajustes.md) |
| `python -m src.registrar_ejecucion` | Genera el [registro de ejecución](docs/registro_ejecucion.md) |
| `python -m src.verificar_registro` | Que el registro esté completo y al día |
| `python -m src.ejecutar_matriz --escribir` | La [Matriz de Pruebas](docs/matriz_pruebas.md) contra la solución levantada |
| `python -m src.verificar_matriz` | Que la matriz y su registro cumplan las 6 reglas |
| `python -m src.verificar_mitigaciones` | Sondas de alucinación y ataques de inyección y fuga, en memoria |
| `python -m src.verificar_riesgos --escribir` | La [matriz de riesgos](docs/matriz_riesgos.md): 6 reglas y la evidencia de cada riesgo |
| `python -m src.verificar_parciales` | El plan, las pruebas parciales y su aislamiento |
| `python -m src.verificar_stack` | La solución levantada con Compose |
| `python -m src.verificar_entrega` | Archivos, Dockerfiles, secretos y documentación |
| `python -m src.buscar_secretos` | Que no haya claves en el repo ni en su historial |

Si cambias un puerto en `compose.yaml`, actualízalo también en `src/verificar_stack.py` y en este README.

## Estructura

- `src/`: código de la API (`src/servicio/`) y scripts del programa.
- `interfaz/`: la página web, con su propio `Dockerfile`.
- `tests/`: pruebas automáticas.
- `docs/`: diseño, registros de pruebas y [verificación cruzada](docs/verificacion_cruzada.md).

Ninguna clave se escribe en el código ni en un archivo que se suba al repositorio.
