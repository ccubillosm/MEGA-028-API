from datetime import date
from decimal import Decimal
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from backend.auth.schemas import ErrorResponse, UserProfile


class InvoiceStatus(str, Enum):
    PAID = "PAID"
    PENDING = "PENDING"
    OVERDUE = "OVERDUE"
    CANCELLED = "CANCELLED"


class InvoiceLineItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    description: str = Field(..., examples=["Suscripción Plan Empresarial - Marzo 2023"])
    quantity: int = Field(..., ge=1, examples=[1])
    unit_price: Decimal = Field(..., ge=0, decimal_places=2, examples=["150.00"])
    subtotal: Decimal = Field(..., ge=0, decimal_places=2, examples=["150.00"])


class InvoiceSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., examples=["1001"])
    invoice_number: str = Field(..., examples=["FAC-2023-0001"])
    owner_id: str = Field(..., examples=["usr-cliente-001"])
    issue_date: date = Field(..., examples=["2023-03-15"])
    due_date: date = Field(..., examples=["2023-04-14"])
    status: InvoiceStatus = Field(..., examples=[InvoiceStatus.PAID])
    currency: str = Field(default="USD", min_length=3, max_length=3, examples=["USD"])
    total_amount: Decimal = Field(..., ge=0, decimal_places=2, examples=["178.50"])


class InvoiceDetail(InvoiceSummary):
    tax_amount: Decimal = Field(..., ge=0, decimal_places=2, examples=["28.50"])
    net_amount: Decimal = Field(..., ge=0, decimal_places=2, examples=["150.00"])
    payment_method: Optional[str] = Field(default=None, examples=["Tarjeta de Crédito"])
    paid_at: Optional[date] = Field(default=None, examples=["2023-03-16"])
    items: List[InvoiceLineItem] = Field(default_factory=list)


class PaginationMeta(BaseModel):
    page: int = Field(..., ge=1, examples=[1])
    limit: int = Field(..., ge=1, le=100, examples=[10])
    total_items: int = Field(..., ge=0, examples=[3])
    total_pages: int = Field(..., ge=0, examples=[1])


class PaginatedInvoiceResponse(BaseModel):
    items: List[InvoiceSummary]
    pagination: PaginationMeta


class InvoiceInDB(InvoiceDetail):
    """Modelo interno almacenado en InvoiceRepository."""

    pass


__all__ = [
    "ErrorResponse",
    "UserProfile",
    "InvoiceStatus",
    "InvoiceLineItem",
    "InvoiceSummary",
    "InvoiceDetail",
    "PaginationMeta",
    "PaginatedInvoiceResponse",
    "InvoiceInDB",
]
