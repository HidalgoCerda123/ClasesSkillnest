"""Contrato de la API: qué entra y qué sale de cada endpoint (Bloque 35)."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


def _no_vacio(valor: str, mensaje: str) -> str:
    if not valor.strip():
        raise ValueError(mensaje)
    return valor


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta del cliente sobre las políticas o el funcionamiento del soporte.",
        examples=["¿Cuántas veces se reintenta una llamada?"],
    )

    @field_validator("pregunta")
    @classmethod
    def pregunta_con_texto(cls, valor):
        return _no_vacio(valor, "Escribe la pregunta.")


class Respuesta(BaseModel):
    respuesta: str = Field(
        description="Respuesta redactada solo con la documentación, con citas como [1]."
    )
    fuentes: list[str] = Field(
        description="Documentos citados en la respuesta. Vacía si la documentación no cubre la pregunta."
    )


class MensajeCliente(BaseModel):
    mensaje: str = Field(
        description="Mensaje que escribió el cliente y que se quiere clasificar.",
        examples=["¿Dónde descargo la factura de mi último pedido?"],
    )

    @field_validator("mensaje")
    @classmethod
    def mensaje_con_texto(cls, valor):
        return _no_vacio(valor, "Escribe el mensaje del cliente.")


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
    precio: float = Field(ge=0, description="Precio pagado por el producto, en pesos.", examples=[50000])
    dias_desde_compra: int = Field(ge=0, description="Días que pasaron desde la compra.", examples=[20])


class CalculoReembolso(BaseModel):
    corresponde: bool = Field(description="True si todavía corresponde algún reembolso.")
    porcentaje: int = Field(description="Porcentaje del precio que se devolvería (0 si no corresponde).")
    monto: float = Field(description="Monto del reembolso, en pesos.")
    mensaje: str = Field(description="Explicación en una frase del resultado.")
