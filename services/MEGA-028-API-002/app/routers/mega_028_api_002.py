import json
from datetime import date
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.schemas.mega_028_api_002 import (
    ErrorResponse,
    InvoiceDetail,
    InvoiceStatus,
    PaginatedInvoiceResponse,
)
from app.services.mega_028_api_002 import (
    InvoiceHTTPException,
    authenticate_bearer_credentials,
    invoice_service,
)
from backend.auth.service import AuthHTTPException

router = APIRouter(prefix="/api/invoices", tags=["Invoices"])
bearer_scheme = HTTPBearer(auto_error=False, scheme_name="BearerAuth")


def _error_response(status_code: int, detail: str, code: str) -> JSONResponse:
    body = ErrorResponse(detail=detail, code=code, status_code=status_code)
    return JSONResponse(status_code=status_code, content=body.model_dump())


@router.get(
    "",
    response_model=PaginatedInvoiceResponse,
    operation_id="list_invoices",
    responses={
        200: {
            "description": "Listado paginado de facturas del titular",
            "model": PaginatedInvoiceResponse,
        },
        401: {"model": ErrorResponse, "description": "No autorizado"},
        422: {
            "model": ErrorResponse,
            "description": "Parámetros o rango de fechas inválidos",
        },
    },
    summary="Listar facturas del titular con filtros y paginación",
)
def list_invoices_endpoint(
    page: int = Query(1, ge=1, description="Número de página"),
    limit: int = Query(10, ge=1, le=100, description="Cantidad de elementos por página"),
    status: Optional[InvoiceStatus] = Query(
        None, description="Filtro opcional por estado de factura"
    ),
    start_date: Optional[date] = Query(
        None, description="Fecha inicial de emisión (YYYY-MM-DD)"
    ),
    end_date: Optional[date] = Query(
        None, description="Fecha final de emisión (YYYY-MM-DD)"
    ),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    try:
        current_user = authenticate_bearer_credentials(credentials)
        return invoice_service.list_invoices(
            owner_id=current_user.id,
            start_date=start_date,
            end_date=end_date,
            status=status,
            page=page,
            limit=limit,
        )
    except (AuthHTTPException, InvoiceHTTPException) as exc:
        return _error_response(exc.status_code, exc.detail, exc.code)


@router.get(
    "/{id}",
    response_model=InvoiceDetail,
    operation_id="get_invoice_detail",
    responses={
        200: {"description": "Detalle de la factura", "model": InvoiceDetail},
        401: {"model": ErrorResponse, "description": "No autorizado"},
        403: {
            "model": ErrorResponse,
            "description": "La factura pertenece a otro titular",
        },
        404: {"model": ErrorResponse, "description": "Factura no encontrada"},
    },
    summary="Obtener detalle de una factura por ID",
)
def get_invoice_detail_endpoint(
    id: str,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    try:
        current_user = authenticate_bearer_credentials(credentials)
        return invoice_service.get_invoice_for_owner(id, current_user.id)
    except (AuthHTTPException, InvoiceHTTPException) as exc:
        return _error_response(exc.status_code, exc.detail, exc.code)


@router.get(
    "/{id}/receipt",
    operation_id="download_invoice_receipt",
    responses={
        200: {
            "description": "Comprobante PDF descargable",
            "headers": {
                "Content-Disposition": {
                    "description": 'attachment; filename="factura_{id}.pdf"',
                    "schema": {"type": "string"},
                }
            },
            "content": {
                "application/pdf": {
                    "schema": {"type": "string", "format": "binary"}
                }
            },
        },
        401: {"model": ErrorResponse, "description": "No autorizado"},
        403: {
            "model": ErrorResponse,
            "description": "La factura pertenece a otro titular",
        },
        404: {"model": ErrorResponse, "description": "Factura no encontrada"},
    },
    summary="Descargar comprobante PDF de una factura",
)
def download_invoice_receipt_endpoint(
    id: str,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    try:
        current_user = authenticate_bearer_credentials(credentials)
        invoice, pdf_bytes = invoice_service.get_receipt_pdf(id, current_user)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="factura_{invoice.id}.pdf"'
            },
        )
    except (AuthHTTPException, InvoiceHTTPException) as exc:
        return _error_response(exc.status_code, exc.detail, exc.code)


def build_invoices_openapi_spec() -> dict:
    """Retorna la especificación OpenAPI 3.0.3 contractual de facturación."""
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "MEGA-028 API - Módulo de Consulta de Facturas",
            "version": "1.0.0",
            "description": (
                "API protegida por BearerAuth para listado paginado de facturas, "
                "consulta de detalle por ID y descarga de comprobante PDF."
            ),
        },
        "security": [{"BearerAuth": []}],
        "paths": {
            "/api/invoices": {
                "get": {
                    "tags": ["Invoices"],
                    "summary": "Listar facturas del titular con filtros y paginación",
                    "operationId": "list_invoices",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {
                            "name": "page",
                            "in": "query",
                            "required": False,
                            "schema": {"type": "integer", "minimum": 1, "default": 1},
                        },
                        {
                            "name": "limit",
                            "in": "query",
                            "required": False,
                            "schema": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 100,
                                "default": 10,
                            },
                        },
                        {
                            "name": "status",
                            "in": "query",
                            "required": False,
                            "schema": {"$ref": "#/components/schemas/InvoiceStatus"},
                        },
                        {
                            "name": "start_date",
                            "in": "query",
                            "required": False,
                            "schema": {"type": "string", "format": "date"},
                        },
                        {
                            "name": "end_date",
                            "in": "query",
                            "required": False,
                            "schema": {"type": "string", "format": "date"},
                        },
                    ],
                    "responses": {
                        "200": {
                            "description": "Listado paginado de facturas del titular",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/PaginatedInvoiceResponse"
                                    }
                                }
                            },
                        },
                        "401": {
                            "description": "No autorizado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                        "422": {
                            "description": "Parámetros o rango de fechas inválidos",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                    },
                }
            },
            "/api/invoices/{id}": {
                "get": {
                    "tags": ["Invoices"],
                    "summary": "Obtener detalle de una factura por ID",
                    "operationId": "get_invoice_detail",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {
                            "name": "id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Detalle de la factura",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/InvoiceDetail"
                                    }
                                }
                            },
                        },
                        "401": {
                            "description": "No autorizado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                        "403": {
                            "description": "La factura pertenece a otro titular",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                        "404": {
                            "description": "Factura no encontrada",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                    },
                }
            },
            "/api/invoices/{id}/receipt": {
                "get": {
                    "tags": ["Invoices"],
                    "summary": "Descargar comprobante PDF de una factura",
                    "operationId": "download_invoice_receipt",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {
                            "name": "id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Comprobante PDF descargable",
                            "headers": {
                                "Content-Disposition": {
                                    "description": 'attachment; filename="factura_{id}.pdf"',
                                    "schema": {"type": "string"},
                                }
                            },
                            "content": {
                                "application/pdf": {
                                    "schema": {"type": "string", "format": "binary"}
                                }
                            },
                        },
                        "401": {
                            "description": "No autorizado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                        "403": {
                            "description": "La factura pertenece a otro titular",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                        "404": {
                            "description": "Factura no encontrada",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            },
                        },
                    },
                }
            },
        },
        "components": {
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                }
            },
            "schemas": {
                "InvoiceStatus": {
                    "type": "string",
                    "enum": ["PAID", "PENDING", "OVERDUE", "CANCELLED"],
                },
                "InvoiceLineItem": {
                    "type": "object",
                    "required": ["description", "quantity", "unit_price", "subtotal"],
                    "properties": {
                        "description": {"type": "string"},
                        "quantity": {"type": "integer", "minimum": 1},
                        "unit_price": {"type": "string"},
                        "subtotal": {"type": "string"},
                    },
                },
                "InvoiceSummary": {
                    "type": "object",
                    "required": [
                        "id",
                        "invoice_number",
                        "owner_id",
                        "issue_date",
                        "due_date",
                        "status",
                        "currency",
                        "total_amount",
                    ],
                    "properties": {
                        "id": {"type": "string"},
                        "invoice_number": {"type": "string"},
                        "owner_id": {"type": "string"},
                        "issue_date": {"type": "string", "format": "date"},
                        "due_date": {"type": "string", "format": "date"},
                        "status": {"$ref": "#/components/schemas/InvoiceStatus"},
                        "currency": {
                            "type": "string",
                            "minLength": 3,
                            "maxLength": 3,
                            "default": "USD",
                        },
                        "total_amount": {"type": "string"},
                    },
                },
                "InvoiceDetail": {
                    "allOf": [
                        {"$ref": "#/components/schemas/InvoiceSummary"},
                        {
                            "type": "object",
                            "required": ["tax_amount", "net_amount", "items"],
                            "properties": {
                                "tax_amount": {"type": "string"},
                                "net_amount": {"type": "string"},
                                "payment_method": {"type": "string", "nullable": True},
                                "paid_at": {
                                    "type": "string",
                                    "format": "date",
                                    "nullable": True,
                                },
                                "items": {
                                    "type": "array",
                                    "items": {
                                        "$ref": "#/components/schemas/InvoiceLineItem"
                                    },
                                },
                            },
                        },
                    ]
                },
                "PaginationMeta": {
                    "type": "object",
                    "required": ["page", "limit", "total_items", "total_pages"],
                    "properties": {
                        "page": {"type": "integer", "minimum": 1},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                        "total_items": {"type": "integer", "minimum": 0},
                        "total_pages": {"type": "integer", "minimum": 0},
                    },
                },
                "PaginatedInvoiceResponse": {
                    "type": "object",
                    "required": ["items", "pagination"],
                    "properties": {
                        "items": {
                            "type": "array",
                            "items": {"$ref": "#/components/schemas/InvoiceSummary"},
                        },
                        "pagination": {"$ref": "#/components/schemas/PaginationMeta"},
                    },
                },
                "ErrorResponse": {
                    "type": "object",
                    "required": ["detail", "code", "status_code"],
                    "properties": {
                        "detail": {"type": "string"},
                        "code": {"type": "string"},
                        "status_code": {"type": "integer"},
                    },
                },
            },
        },
    }


def export_invoices_openapi(
    output_path: Path = Path("contracts/invoices_openapi.json"),
) -> Path:
    schema = build_invoices_openapi_spec()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(schema, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return output_path
