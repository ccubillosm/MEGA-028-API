import math
import os
import unicodedata
from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

import jwt
from fastapi.security import HTTPAuthorizationCredentials

from app.schemas.mega_028_api_002 import (
    InvoiceDetail,
    InvoiceInDB,
    InvoiceLineItem,
    InvoiceStatus,
    InvoiceSummary,
    PaginatedInvoiceResponse,
    PaginationMeta,
    UserProfile,
)
from backend.auth.schemas import TokenPayload
from backend.auth.service import AuthHTTPException, auth_service

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")
JWT_ALGORITHM = "HS256"


class InvoiceHTTPException(Exception):
    def __init__(self, status_code: int, detail: str, code: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.code = code


def authenticate_bearer_credentials(
    credentials: Optional[HTTPAuthorizationCredentials],
) -> UserProfile:
    """Valida el token Bearer JWT usando HS256, clave compartida y claim sub."""
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):
        raise AuthHTTPException(
            status_code=401,
            detail="Token de autenticación requerido",
            code="UNAUTHORIZED",
        )

    token = credentials.credentials
    try:
        raw_payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )
        payload = TokenPayload.model_validate(raw_payload)
    except Exception as exc:
        raise AuthHTTPException(
            status_code=401,
            detail="Token inválido o expirado",
            code="INVALID_TOKEN",
        ) from exc

    if payload.token_type != "access":
        raise AuthHTTPException(
            status_code=401,
            detail="Token inválido o expirado",
            code="INVALID_TOKEN_TYPE",
        )

    return auth_service.get_user_profile(payload.sub)


def _escape_pdf_text(text: str) -> str:
    """Normaliza texto a ASCII seguro y escapa caracteres reservados de PDF."""
    normalized = (
        unicodedata.normalize("NFKD", str(text))
        .encode("ascii", "ignore")
        .decode("ascii")
    )
    return (
        normalized.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )


def generate_receipt_pdf(invoice: InvoiceDetail, owner_email: str) -> bytes:
    """Genera un comprobante binario PDF 1.4 válido en memoria (Python puro)."""
    lines = [
        "COMPROBANTE DE FACTURA",
        "------------------------------------------------------------",
        f"ID Factura: {invoice.id}",
        f"Folio: {invoice.invoice_number}",
        f"Titular: {owner_email}",
        f"Fecha Emision: {invoice.issue_date.isoformat()}",
        f"Fecha Vencimiento: {invoice.due_date.isoformat()}",
        f"Estado: {invoice.status.value}",
        f"Moneda: {invoice.currency}",
    ]
    if invoice.payment_method:
        lines.append(f"Metodo de Pago: {invoice.payment_method}")
    if invoice.paid_at:
        lines.append(f"Fecha de Pago: {invoice.paid_at.isoformat()}")

    lines.append("")
    lines.append("DETALLE DE ITEMS:")
    for item in invoice.items:
        lines.append(
            f"- {item.description} | Cant: {item.quantity} | "
            f"PU: {item.unit_price:.2f} | Subtotal: {item.subtotal:.2f}"
        )

    lines.append("------------------------------------------------------------")
    lines.append(f"Neto: {invoice.currency} {invoice.net_amount:.2f}")
    lines.append(f"Impuesto: {invoice.currency} {invoice.tax_amount:.2f}")
    lines.append(f"TOTAL: {invoice.currency} {invoice.total_amount:.2f}")

    text_commands = ["BT", "/F1 11 Tf", "50 760 Td", "16 TL"]
    for idx, line in enumerate(lines):
        escaped = _escape_pdf_text(line)
        if idx == 0:
            text_commands.append(f"({escaped}) Tj")
        else:
            text_commands.append(f"T* ({escaped}) Tj")
    text_commands.append("ET")

    content_stream = "\n".join(text_commands).encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n"
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\n"
            b"endobj\n"
        ),
        (
            b"4 0 obj\n"
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\n"
            b"endobj\n"
        ),
        (
            f"5 0 obj\n<< /Length {len(content_stream)} >>\nstream\n".encode("ascii")
            + content_stream
            + b"\nendstream\nendobj\n"
        ),
    ]

    buffer = bytearray(b"%PDF-1.4\n")
    offsets: List[int] = [0]
    for obj in objects:
        offsets.append(len(buffer))
        buffer.extend(obj)

    xref_offset = len(buffer)
    buffer.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    buffer.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        buffer.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

    trailer = (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n"
    )
    buffer.extend(trailer.encode("ascii"))
    return bytes(buffer)


class InvoiceRepository:
    def __init__(self) -> None:
        self._invoices_by_id: Dict[str, InvoiceInDB] = {}
        self._seed_default_invoices()

    def _seed_default_invoices(self) -> None:
        cliente_user = auth_service.repository.get_by_email("cliente_test@example.com")
        soporte_user = auth_service.repository.get_by_email("soporte_test@example.com")

        cliente_id = cliente_user.id if cliente_user is not None else "usr-cliente-001"
        soporte_id = soporte_user.id if soporte_user is not None else "usr-soporte-001"

        defaults = [
            InvoiceInDB(
                id="1001",
                invoice_number="FAC-2023-0001",
                owner_id=cliente_id,
                issue_date=date(2023, 3, 15),
                due_date=date(2023, 4, 14),
                status=InvoiceStatus.PAID,
                currency="USD",
                net_amount=Decimal("150.00"),
                tax_amount=Decimal("28.50"),
                total_amount=Decimal("178.50"),
                payment_method="Tarjeta de Crédito",
                paid_at=date(2023, 3, 16),
                items=[
                    InvoiceLineItem(
                        description="Suscripción Plan Empresarial - Marzo 2023",
                        quantity=1,
                        unit_price=Decimal("150.00"),
                        subtotal=Decimal("150.00"),
                    )
                ],
            ),
            InvoiceInDB(
                id="1002",
                invoice_number="FAC-2023-0002",
                owner_id=cliente_id,
                issue_date=date(2023, 7, 20),
                due_date=date(2023, 8, 19),
                status=InvoiceStatus.PAID,
                currency="USD",
                net_amount=Decimal("200.00"),
                tax_amount=Decimal("38.00"),
                total_amount=Decimal("238.00"),
                payment_method="Transferencia Bancaria",
                paid_at=date(2023, 7, 22),
                items=[
                    InvoiceLineItem(
                        description="Suscripción Plan Empresarial - Julio 2023",
                        quantity=1,
                        unit_price=Decimal("150.00"),
                        subtotal=Decimal("150.00"),
                    ),
                    InvoiceLineItem(
                        description="Paquete adicional de almacenamiento",
                        quantity=1,
                        unit_price=Decimal("50.00"),
                        subtotal=Decimal("50.00"),
                    ),
                ],
            ),
            InvoiceInDB(
                id="1003",
                invoice_number="FAC-2023-0003",
                owner_id=cliente_id,
                issue_date=date(2023, 10, 5),
                due_date=date(2023, 11, 4),
                status=InvoiceStatus.PENDING,
                currency="USD",
                net_amount=Decimal("120.00"),
                tax_amount=Decimal("22.80"),
                total_amount=Decimal("142.80"),
                payment_method=None,
                paid_at=None,
                items=[
                    InvoiceLineItem(
                        description="Mantenimiento y soporte extendido - Q4 2023",
                        quantity=1,
                        unit_price=Decimal("120.00"),
                        subtotal=Decimal("120.00"),
                    )
                ],
            ),
            InvoiceInDB(
                id="1004",
                invoice_number="FAC-2024-0001",
                owner_id=cliente_id,
                issue_date=date(2024, 1, 10),
                due_date=date(2024, 2, 9),
                status=InvoiceStatus.OVERDUE,
                currency="USD",
                net_amount=Decimal("300.00"),
                tax_amount=Decimal("57.00"),
                total_amount=Decimal("357.00"),
                payment_method=None,
                paid_at=None,
                items=[
                    InvoiceLineItem(
                        description="Renovación anual de licencias - 2024",
                        quantity=2,
                        unit_price=Decimal("150.00"),
                        subtotal=Decimal("300.00"),
                    )
                ],
            ),
            InvoiceInDB(
                id="2001",
                invoice_number="FAC-2023-9001",
                owner_id=soporte_id,
                issue_date=date(2023, 5, 12),
                due_date=date(2023, 6, 11),
                status=InvoiceStatus.PAID,
                currency="USD",
                net_amount=Decimal("500.00"),
                tax_amount=Decimal("95.00"),
                total_amount=Decimal("595.00"),
                payment_method="Tarjeta Corporativa",
                paid_at=date(2023, 5, 12),
                items=[
                    InvoiceLineItem(
                        description="Servicios de infraestructura interna",
                        quantity=1,
                        unit_price=Decimal("500.00"),
                        subtotal=Decimal("500.00"),
                    )
                ],
            ),
        ]

        for inv in defaults:
            self._invoices_by_id[inv.id] = inv

    def find_by_owner(self, owner_id: str) -> List[InvoiceInDB]:
        return [
            inv for inv in self._invoices_by_id.values() if inv.owner_id == owner_id
        ]

    def get_by_id(self, invoice_id: str) -> Optional[InvoiceInDB]:
        return self._invoices_by_id.get(invoice_id)


class InvoiceService:
    def __init__(self, repository: Optional[InvoiceRepository] = None) -> None:
        self.repository = repository or InvoiceRepository()

    def list_invoices(
        self,
        owner_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        status: Optional[InvoiceStatus] = None,
        page: int = 1,
        limit: int = 10,
    ) -> PaginatedInvoiceResponse:
        if start_date is not None and end_date is not None and start_date > end_date:
            raise InvoiceHTTPException(
                status_code=422,
                detail="start_date no puede ser mayor que end_date",
                code="INVALID_DATE_RANGE",
            )

        items = self.repository.find_by_owner(owner_id)
        if status is not None:
            items = [inv for inv in items if inv.status == status]
        if start_date is not None:
            items = [inv for inv in items if inv.issue_date >= start_date]
        if end_date is not None:
            items = [inv for inv in items if inv.issue_date <= end_date]

        items.sort(key=lambda inv: (-inv.issue_date.toordinal(), inv.id))

        total_items = len(items)
        total_pages = math.ceil(total_items / limit) if total_items > 0 else 0
        start_idx = (page - 1) * limit
        page_slice = items[start_idx : start_idx + limit]

        return PaginatedInvoiceResponse(
            items=[InvoiceSummary.model_validate(inv) for inv in page_slice],
            pagination=PaginationMeta(
                page=page,
                limit=limit,
                total_items=total_items,
                total_pages=total_pages,
            ),
        )

    def get_invoice_for_owner(self, invoice_id: str, owner_id: str) -> InvoiceDetail:
        invoice = self.repository.get_by_id(invoice_id)
        if invoice is None:
            raise InvoiceHTTPException(
                status_code=404,
                detail=f"Factura '{invoice_id}' no encontrada",
                code="INVOICE_NOT_FOUND",
            )
        if invoice.owner_id != owner_id:
            raise InvoiceHTTPException(
                status_code=403,
                detail="No tiene permisos para acceder a esta factura",
                code="FORBIDDEN_INVOICE_ACCESS",
            )
        return InvoiceDetail.model_validate(invoice)

    def get_receipt_pdf(
        self, invoice_id: str, owner: UserProfile
    ) -> Tuple[InvoiceDetail, bytes]:
        invoice = self.get_invoice_for_owner(invoice_id, owner.id)
        pdf_bytes = generate_receipt_pdf(invoice, owner.email)
        return invoice, pdf_bytes


invoice_service = InvoiceService()
