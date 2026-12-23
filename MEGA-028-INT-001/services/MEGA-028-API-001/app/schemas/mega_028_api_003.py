from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from backend.auth.schemas import UserProfile, UserRole


class TicketStatus(str, Enum):
    ABIERTO = "abierto"
    EN_PROGRESO = "en_progreso"
    RESUELTO = "resuelto"
    CERRADO = "cerrado"


class SupportErrorResponse(BaseModel):
    detail: str = Field(..., examples=["No se pueden modificar tickets cerrados"])
    code: str = Field(..., examples=["TICKET_CLOSED"])


class TicketReply(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., examples=["REP-001"])
    author_id: str = Field(..., examples=["usr-soporte-001"])
    author_email: EmailStr = Field(..., examples=["soporte_test@example.com"])
    author_role: UserRole = Field(..., examples=[UserRole.SOPORTE])
    mensaje: str = Field(
        ...,
        min_length=1,
        examples=["Hemos revisado su incidencia y restablecido su sesión."],
    )
    created_at: datetime = Field(..., examples=["2026-12-22T20:15:00Z"])


class TicketCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    asunto: str = Field(
        ..., min_length=1, max_length=200, examples=["Error de login"]
    )
    descripcion: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        examples=["No puedo acceder a mi cuenta"],
    )
    categoria: str = Field(
        default="general", min_length=1, max_length=60, examples=["acceso"]
    )

    @field_validator("asunto", "descripcion", "categoria")
    @classmethod
    def validate_non_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("El campo no puede estar vacío ni contener solo espacios")
        return stripped


class TicketUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    respuesta: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=4000,
        examples=["Hemos revisado su incidencia y restablecido su sesión."],
    )
    estado: Optional[TicketStatus] = Field(
        default=None, examples=[TicketStatus.EN_PROGRESO]
    )

    @field_validator("respuesta")
    @classmethod
    def validate_respuesta_non_blank(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError(
                "La respuesta no puede estar vacía ni contener solo espacios"
            )
        return stripped

    @model_validator(mode="after")
    def validate_at_least_one_field(self) -> "TicketUpdateRequest":
        if self.respuesta is None and self.estado is None:
            raise ValueError(
                "Debe proporcionar al menos 'respuesta' o 'estado' para actualizar el ticket"
            )
        return self


class TicketSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., examples=["TICK-001"])
    asunto: str = Field(..., examples=["Error de login"])
    categoria: str = Field(..., examples=["acceso"])
    estado: TicketStatus = Field(..., examples=[TicketStatus.ABIERTO])
    owner_id: str = Field(..., examples=["usr-cliente-001"])
    owner_email: EmailStr = Field(..., examples=["cliente_test@example.com"])
    created_at: datetime = Field(..., examples=["2026-12-22T20:00:00Z"])
    updated_at: datetime = Field(..., examples=["2026-12-22T20:00:00Z"])


class TicketDetail(TicketSummary):
    descripcion: str = Field(..., examples=["No puedo acceder a mi cuenta"])
    respuestas: List[TicketReply] = Field(default_factory=list)


class TicketListResponse(BaseModel):
    items: List[TicketSummary]
    total: int = Field(..., ge=0, examples=[1])


class TicketInDB(TicketDetail):
    """Modelo interno persistido en TicketRepository."""

    pass


__all__ = [
    "SupportErrorResponse",
    "TicketCreateRequest",
    "TicketDetail",
    "TicketInDB",
    "TicketListResponse",
    "TicketReply",
    "TicketStatus",
    "TicketSummary",
    "TicketUpdateRequest",
    "UserProfile",
    "UserRole",
]
