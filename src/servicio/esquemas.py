"""Contrato de la API: qué entra y qué sale de cada endpoint (Bloque 35)."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

MAX_CARACTERES = 500

# Se recortan los espacios antes de medir: "   " cuenta como vacío.
TextoCliente = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_CARACTERES)
]


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Identificador estable del error.", examples=["entrada_invalida"])
    mensaje: str = Field(description="Explicación para quien llama.", examples=["Escribe la pregunta."])


class Consulta(BaseModel):
    pregunta: TextoCliente = Field(
        description="Pregunta del cliente sobre las políticas o el funcionamiento del soporte.",
        examples=["¿Cuántas veces se reintenta una llamada?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(
        description="Respuesta redactada solo con la documentación, con citas como [1]."
    )
    fuentes: list[str] = Field(
        description="Documentos citados en la respuesta. Vacía si la documentación no cubre la pregunta."
    )


class MensajeCliente(BaseModel):
    mensaje: TextoCliente = Field(
        description="Mensaje que escribió el cliente y que se quiere clasificar.",
        examples=["¿Dónde descargo la factura de mi último pedido?"],
    )


class Clasificacion(BaseModel):
    categoria: Literal["pregunta", "queja", "sugerencia"] = Field(
        description="Tipo de mensaje."
    )
    prioridad: Literal["alta", "media", "baja"] = Field(
        description="Urgencia con la que debe atenderse el mensaje."
    )


class EstadoTicket(BaseModel):
    numero_ticket: str = Field(description="Número del ticket consultado.", examples=["T-1001"])
    estado: str = Field(description="Estado actual del ticket.")
    historial: list[str] | None = Field(
        default=None,
        description="Pasos anteriores del ticket. Solo viene si se pide con incluir_historial.",
    )


class SolicitudReembolso(BaseModel):
    precio: float = Field(ge=0, allow_inf_nan=False, description="Precio pagado por el producto, en pesos.", examples=[50000])
    dias_desde_compra: int = Field(ge=0, description="Días que pasaron desde la compra.", examples=[20])


class CalculoReembolso(BaseModel):
    corresponde: bool = Field(description="True si todavía corresponde algún reembolso.")
    porcentaje: int = Field(description="Porcentaje del precio que se devolvería (0 si no corresponde).")
    monto: float = Field(description="Monto del reembolso, en pesos.")
    mensaje: str = Field(description="Explicación en una frase del resultado.")
