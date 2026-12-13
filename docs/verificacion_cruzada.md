# Verificación cruzada del despliegue (Bloque 38)

- Fecha: 2026-12-13
- Quién verificó: Claude (asistente de IA), que también escribió parte de la solución. **No es la revisión de un compañero.**
- Método: copia limpia de los archivos del repositorio, sin `.env`, sin `vectorstore/` y sin entorno de Python, siguiendo los pasos del `README.md`. La clave se copió al `.env` nuevo, como haría quien usa la suya.
- Entorno: Windows 11 con Docker Desktop.
- Límites: no se probó el `git clone` (los cambios aún no estaban publicados) ni los pasos propios de Linux o macOS; las imágenes reutilizaron la caché de Docker.

## Criterios

Los seis criterios los definí a partir de lo que debe permitir el README.

| N.º | Criterio | Resultado | Evidencia |
| --- | --- | --- | --- |
| C1 | Los requisitos previos están claros y se pueden comprobar | Cumple | Docker, Compose, clave propia y puertos 8000 y 8080, con sus comandos |
| C2 | Se puede configurar sin leer el código | Cumple | `.env` creado desde `.env.example`, con una sola clave que rellenar |
| C3 | La solución arranca siguiendo los pasos | Cumple | Construcción, índice (`23 chunks de 7 documentos`) y `up --wait` con los dos servicios `healthy` |
| C4 | La comprobación documentada da lo que promete | Cumple | `modelo_configurado: true`; la interfaz responde «hasta 3 veces» con `reintentos.md`; T-1001 responde y T-9999 da 404 |
| C5 | No hace falta ningún secreto del autor y sin clave falla con claridad | Cumple | Sin clave la API arranca, `/salud` lo avisa y `/consultas` responde 503 |
| C6 | Se explica cómo detener y resolver problemas | Cumple | `docker compose down` deja los puertos libres y conserva el índice |

## Hallazgos

| N.º | Hallazgo | Decisión |
| --- | --- | --- |
| H1 | Sin `GEMINI_API_KEY`, `/consultas` cortaba la petición con un error no controlado | Corregido: responde 503 `modelo_no_configurado` |
| H2 | Un cuerpo que no era UTF-8 devolvía un mensaje en inglés | Corregido: responde 400 `cuerpo_ilegible` en español |
| H3 | El índice de la documentación no viene en el repositorio | Se mantiene fuera de Git; el paso 4 del README lo crea |
| H4 | Un JSON roto enviado directamente a `/preguntar` de la interfaz responde con el formato de FastAPI, no con `codigo` y `mensaje` | Se deja: la página no puede generar ese caso |
| H5 | El permiso de `vectorstore/` en Linux no se ha probado | Queda documentado en el README, pendiente de probar |

## Revisión de un compañero

Pendiente.
