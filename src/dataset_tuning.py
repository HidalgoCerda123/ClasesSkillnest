"""Dataset validado para personalizar un modelo con PEFT (Bloque 29).

Tarea elegida (de enrutamiento.py): clasificar un mensaje de soporte y
devolver SIEMPRE un JSON con formato fijo: {"categoria": ..., "prioridad": ...}.
Es un problema de comportamiento (formato y criterio consistentes), no de
información faltante: por eso se resuelve con tuning y no con RAG.

Uso: python -m src.dataset_tuning   (valida el dataset; no envía ningún trabajo)
"""

import json
import time
from collections import Counter

from google.genai import types

CLAVES_ESPERADAS = {"categoria", "prioridad"}
ESTADOS_FINALES = {
    "JOB_STATE_SUCCEEDED",
    "JOB_STATE_FAILED",
    "JOB_STATE_CANCELLED",
    "JOB_STATE_PARTIALLY_SUCCEEDED",
}

# (mensaje del cliente, salida exacta que el modelo debe aprender)
EJEMPLOS_RAW = [
    # --- preguntas ---
    ("¿Cómo puedo ver el estado de mi ticket T-1001?",
     {"categoria": "pregunta", "prioridad": "baja"}),
    ("¿Cuánto tarda en llegar el reembolso a mi tarjeta?",
     {"categoria": "pregunta", "prioridad": "media"}),
    ("Necesito saber si puedo cambiar el correo de mi cuenta.",
     {"categoria": "pregunta", "prioridad": "baja"}),
    ("¿Por qué me aparece un error 429 al enviar mi consulta?",
     {"categoria": "pregunta", "prioridad": "media"}),
    ("¿Hasta cuántos días después de la compra puedo pedir la devolución completa?",
     {"categoria": "pregunta", "prioridad": "media"}),
    # --- quejas ---
    ("Llevo tres días esperando respuesta a mi ticket y nadie me contesta.",
     {"categoria": "queja", "prioridad": "alta"}),
    ("Me cobraron dos veces el mismo pedido y necesito que lo arreglen ya.",
     {"categoria": "queja", "prioridad": "alta"}),
    ("La aplicación se cierra sola cada vez que abro el historial, es molesto.",
     {"categoria": "queja", "prioridad": "media"}),
    ("El chat me respondió con un mensaje genérico que no tenía nada que ver con mi problema.",
     {"categoria": "queja", "prioridad": "media"}),
    ("No me gustó que el reembolso llegara con un descuento sin avisarme.",
     {"categoria": "queja", "prioridad": "alta"}),
    # --- sugerencias ---
    ("Sería genial poder adjuntar capturas de pantalla al abrir un ticket.",
     {"categoria": "sugerencia", "prioridad": "baja"}),
    ("Les sugiero agregar un modo oscuro a la aplicación.",
     {"categoria": "sugerencia", "prioridad": "baja"}),
    ("Podrían avisar por correo cuando cambie el estado de mi ticket.",
     {"categoria": "sugerencia", "prioridad": "media"}),
    ("Propongo que el historial se pueda exportar a PDF.",
     {"categoria": "sugerencia", "prioridad": "baja"}),
    ("Estaría bien que el agente confirmara el monto antes de aprobar un reembolso.",
     {"categoria": "sugerencia", "prioridad": "media"}),
]


def chequear_balance(ejemplos_raw: list, clave: str) -> Counter:
    """Cuenta cuántos ejemplos hay por valor de `clave` en la salida."""
    return Counter(salida[clave] for _, salida in ejemplos_raw)


def construir_ejemplos(ejemplos_raw: list) -> list:
    return [
        types.TuningExample(
            text_input=texto, output=json.dumps(salida, ensure_ascii=False)
        )
        for texto, salida in ejemplos_raw
    ]


def validar_dataset(examples: list, claves_esperadas: set) -> list[str]:
    """Devuelve la lista de problemas encontrados (vacía = dataset listo)."""
    problemas = []
    vistos = set()
    for i, ejemplo in enumerate(examples):
        texto = (ejemplo.text_input or "").strip()
        salida = (ejemplo.output or "").strip()
        if not texto:
            problemas.append(f"ejemplo {i}: text_input vacío")
        elif texto in vistos:
            problemas.append(f"ejemplo {i}: text_input duplicado")
        vistos.add(texto)
        if not salida:
            problemas.append(f"ejemplo {i}: output vacío")
            continue
        try:
            datos = json.loads(salida)
        except json.JSONDecodeError:
            problemas.append(f"ejemplo {i}: output no es JSON válido")
            continue
        if not isinstance(datos, dict):
            problemas.append(f"ejemplo {i}: output no es un objeto JSON")
            continue
        faltantes = claves_esperadas - datos.keys()
        if faltantes:
            problemas.append(f"ejemplo {i}: faltan claves {sorted(faltantes)}")
    return problemas


def esperar_a_que_termine(client, nombre_trabajo: str, intervalo_segundos: int = 30):
    """Consulta el trabajo de tuning hasta un estado final (uso opcional)."""
    while True:
        trabajo = client.tunings.get(name=nombre_trabajo)
        estado = trabajo.state.name
        print(f"Estado: {estado}")
        if estado in ESTADOS_FINALES:
            return trabajo
        time.sleep(intervalo_segundos)


if __name__ == "__main__":
    for clave in sorted(CLAVES_ESPERADAS):
        print(f"Balance de {clave}: {dict(chequear_balance(EJEMPLOS_RAW, clave))}")

    ejemplos = construir_ejemplos(EJEMPLOS_RAW)
    problemas = validar_dataset(ejemplos, CLAVES_ESPERADAS)
    print(f"\nEjemplos: {len(ejemplos)} | problemas: {problemas}")

    # Prueba del validador: se rompe un ejemplo a propósito.
    roto = construir_ejemplos(EJEMPLOS_RAW)
    roto[0].output = '{"categoria": "pregunta"'      # JSON inválido
    roto[1].output = '{"categoria": "pregunta"}'     # falta "prioridad"
    roto[2].text_input = roto[3].text_input          # duplicado
    roto[4].text_input = "  "                        # vacío
    print("\nDataset roto a propósito:")
    for problema in validar_dataset(roto, CLAVES_ESPERADAS):
        print(f"  - {problema}")
