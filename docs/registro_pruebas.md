# Registro de pruebas del servicio

- Fecha: 2026-12-13 16:02
- Servicio: http://127.0.0.1:8036
- Resultado: 15 de 15 casos pasan

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
| --- | --- | --- | --- | --- | --- |
| V-01 | CA-03: ticket T-1001 con su historial | GET `/tickets/T-1001?incluir_historial=true` | 200 | 200 | PASA |
| V-02 | CA-07: reembolso a 20 días (80 %) | POST `/reembolsos/calculos` | 200 | 200 | PASA |
| V-03 | CA-01: clasificar una pregunta (usa el modelo) | POST `/clasificaciones` | 200 | 200 | PASA |
| V-04 | CA-05: pregunta cubierta por la documentación (usa el modelo) | POST `/consultas` | 200 | 200 | PASA |
| I-01 | Falta el campo obligatorio | POST `/clasificaciones` | 422 | 422 | PASA |
| I-02 | CA-02: mensaje vacío | POST `/clasificaciones` | 422 | 422 | PASA |
| I-03 | Pregunta con solo espacios | POST `/consultas` | 422 | 422 | PASA |
| I-04 | Pregunta de 600 caracteres (máximo 500) | POST `/consultas` | 422 | 422 | PASA |
| I-05 | Tipo equivocado: precio con letras | POST `/reembolsos/calculos` | 422 | 422 | PASA |
| I-06 | Precio negativo | POST `/reembolsos/calculos` | 422 | 422 | PASA |
| I-07 | JSON cortado | POST `/consultas` | 422 | 422 | PASA |
| I-08 | Número de ticket mal formado | GET `/tickets/ABC` | 422 | 422 | PASA |
| I-09 | CA-04: ticket inexistente | GET `/tickets/T-9999` | 404 | 404 | PASA |
| I-10 | Método no permitido | GET `/consultas` | 405 | 405 | PASA |
| I-11 | Ruta inexistente | GET `/no-existe` | 404 | 404 | PASA |
