import json
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.schemas.mega_028_api_003 import (
    SupportErrorResponse,
    TicketCreateRequest,
    TicketDetail,
    TicketListResponse,
    TicketStatus,
    TicketUpdateRequest,
)
from app.services.mega_028_api_003 import (
    SupportHTTPException,
    authenticate_bearer_credentials,
    support_service,
)
from backend.auth.service import AuthHTTPException

router = APIRouter(prefix="/api/support", tags=["Support"])
bearer_scheme = HTTPBearer(auto_error=False, scheme_name="BearerAuth")


def _error_response(status_code: int, detail: str, code: str) -> JSONResponse:
    body = SupportErrorResponse(detail=detail, code=code)
    return JSONResponse(status_code=status_code, content=body.model_dump())


@router.post(
    "/tickets",
    status_code=status.HTTP_201_CREATED,
    response_model=TicketDetail,
    operation_id="createSupportTicket",
    summary="Crear un nuevo ticket de soporte",
    description=(
        "Crea un ticket asociado al usuario autenticado con estado inicial 'abierto'. "
        "Requiere asunto y descripcion."
    ),
    responses={
        201: {
            "description": "Ticket creado exitosamente en estado abierto",
            "model": TicketDetail,
        },
        401: {
            "description": "Token JWT ausente, inválido o expirado",
            "model": SupportErrorResponse,
        },
    },
)
def create_ticket_endpoint(
    payload: TicketCreateRequest,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    try:
        current_user = authenticate_bearer_credentials(credentials)
        return support_service.create_ticket(payload=payload, current_user=current_user)
    except (AuthHTTPException, SupportHTTPException) as exc:
        return _error_response(exc.status_code, exc.detail, exc.code)


@router.get(
    "/tickets",
    response_model=TicketListResponse,
    operation_id="listSupportTickets",
    summary="Listar tickets de soporte con filtro opcional por estado",
    description=(
        "Retorna únicamente los tickets propios cuando el rol autenticado es 'cliente' "
        "y todos los tickets del sistema cuando el rol es 'soporte'. Permite filtrar por estado."
    ),
    responses={
        200: {
            "description": "Listado de tickets autorizados para el usuario autenticado",
            "model": TicketListResponse,
        },
        401: {
            "description": "Token JWT ausente, inválido o expirado",
            "model": SupportErrorResponse,
        },
    },
)
def list_tickets_endpoint(
    estado: Optional[TicketStatus] = Query(
        default=None,
        description="Filtra los tickets por su estado dentro del ciclo de vida.",
    ),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    try:
        current_user = authenticate_bearer_credentials(credentials)
        return support_service.list_tickets(current_user=current_user, estado=estado)
    except (AuthHTTPException, SupportHTTPException) as exc:
        return _error_response(exc.status_code, exc.detail, exc.code)


@router.get(
    "/tickets/{id}",
    response_model=TicketDetail,
    operation_id="getSupportTicketById",
    summary="Consultar detalle de un ticket de soporte",
    description=(
        "Obtiene el detalle completo y el historial de respuestas de un ticket. "
        "Un usuario con rol 'cliente' solo puede consultar sus propios tickets; "
        "un usuario con rol 'soporte' puede consultar cualquier ticket."
    ),
    responses={
        200: {
            "description": "Detalle del ticket solicitado",
            "model": TicketDetail,
        },
        401: {
            "description": "Token JWT ausente, inválido o expirado",
            "model": SupportErrorResponse,
        },
        403: {
            "description": "Acceso denegado por intentar consultar un ticket perteneciente a otro usuario",
            "model": SupportErrorResponse,
        },
        404: {
            "description": "Ticket no encontrado",
            "model": SupportErrorResponse,
        },
    },
)
def get_ticket_endpoint(
    id: str,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    try:
        current_user = authenticate_bearer_credentials(credentials)
        return support_service.get_ticket_by_id(ticket_id=id, current_user=current_user)
    except (AuthHTTPException, SupportHTTPException) as exc:
        return _error_response(exc.status_code, exc.detail, exc.code)


@router.patch(
    "/tickets/{id}",
    response_model=TicketDetail,
    operation_id="updateSupportTicket",
    summary="Responder o actualizar el estado de un ticket de soporte",
    description=(
        "Agrega una nueva respuesta y/o actualiza el estado del ticket. "
        "Rechaza con 400 cualquier intento de modificar un ticket en estado 'cerrado'. "
        "Un 'cliente' solo puede actualizar su propio ticket (agregar respuesta o cerrar); "
        "un agente con rol 'soporte' puede actualizar cualquier ticket no cerrado."
    ),
    responses={
        200: {
            "description": "Ticket actualizado exitosamente",
            "model": TicketDetail,
        },
        400: {
            "description": "El ticket se encuentra cerrado y no admite nuevas actualizaciones ni respuestas",
            "model": SupportErrorResponse,
        },
        401: {
            "description": "Token JWT ausente, inválido o expirado",
            "model": SupportErrorResponse,
        },
        403: {
            "description": "El usuario no posee permisos para modificar el ticket o aplicar el estado solicitado",
            "model": SupportErrorResponse,
        },
        404: {
            "description": "Ticket no encontrado",
            "model": SupportErrorResponse,
        },
    },
)
def update_ticket_endpoint(
    id: str,
    payload: TicketUpdateRequest,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    try:
        current_user = authenticate_bearer_credentials(credentials)
        return support_service.update_ticket(
            ticket_id=id, payload=payload, current_user=current_user
        )
    except (AuthHTTPException, SupportHTTPException) as exc:
        return _error_response(exc.status_code, exc.detail, exc.code)


def build_support_openapi_spec() -> dict:
    """Retorna la especificación OpenAPI 3.0.3 contractual del servicio de soporte."""
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "MEGA-028 API - Servicio de Panel de Soporte y Gestión de Tickets",
            "description": (
                "Contrato OpenAPI 3.0.3 para la creación, consulta filtrada por estado, "
                "respuesta y cierre de tickets de soporte técnico, protegido con Bearer JWT "
                "y control de acceso basado en roles (cliente y soporte) conforme a auth_openapi.json."
            ),
            "version": "1.0.0",
        },
        "servers": [{"url": "/", "description": "Servidor actual"}],
        "tags": [
            {
                "name": "Support",
                "description": "Operaciones de gestión y ciclo de vida de tickets de soporte técnico.",
            }
        ],
        "paths": {
            "/api/support/tickets": {
                "post": {
                    "tags": ["Support"],
                    "summary": "Crear un nuevo ticket de soporte",
                    "description": (
                        "Crea un ticket asociado al usuario autenticado con estado inicial 'abierto'. "
                        "Requiere asunto y descripcion."
                    ),
                    "operationId": "createSupportTicket",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "$ref": "#/components/schemas/TicketCreateRequest"
                                }
                            }
                        },
                    },
                    "responses": {
                        "201": {
                            "description": "Ticket creado exitosamente en estado abierto",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/TicketDetail"
                                    }
                                }
                            },
                        },
                        "401": {
                            "description": "Token JWT ausente, inválido o expirado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "Token de autenticación requerido",
                                        "code": "UNAUTHORIZED",
                                    },
                                }
                            },
                        },
                        "422": {
                            "description": "Error de validación en el cuerpo de la petición",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/HTTPValidationError"
                                    }
                                }
                            },
                        },
                    },
                },
                "get": {
                    "tags": ["Support"],
                    "summary": "Listar tickets de soporte con filtro opcional por estado",
                    "description": (
                        "Retorna únicamente los tickets propios cuando el rol autenticado es 'cliente' "
                        "y todos los tickets del sistema cuando el rol es 'soporte'. Permite filtrar por estado."
                    ),
                    "operationId": "listSupportTickets",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {
                            "name": "estado",
                            "in": "query",
                            "required": False,
                            "description": "Filtra los tickets por su estado dentro del ciclo de vida.",
                            "schema": {"$ref": "#/components/schemas/TicketStatus"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Listado de tickets autorizados para el usuario autenticado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/TicketListResponse"
                                    }
                                }
                            },
                        },
                        "401": {
                            "description": "Token JWT ausente, inválido o expirado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "Token de autenticación requerido",
                                        "code": "UNAUTHORIZED",
                                    },
                                }
                            },
                        },
                        "422": {
                            "description": "Parámetro de consulta estado inválido",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/HTTPValidationError"
                                    }
                                }
                            },
                        },
                    },
                },
            },
            "/api/support/tickets/{id}": {
                "get": {
                    "tags": ["Support"],
                    "summary": "Consultar detalle de un ticket de soporte",
                    "description": (
                        "Obtiene el detalle completo y el historial de respuestas de un ticket. "
                        "Un usuario con rol 'cliente' solo puede consultar sus propios tickets; "
                        "un usuario con rol 'soporte' puede consultar cualquier ticket."
                    ),
                    "operationId": "getSupportTicketById",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {
                            "name": "id",
                            "in": "path",
                            "required": True,
                            "description": "Identificador único del ticket (ej. TICK-001).",
                            "schema": {"type": "string", "example": "TICK-001"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Detalle del ticket solicitado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/TicketDetail"
                                    }
                                }
                            },
                        },
                        "401": {
                            "description": "Token JWT ausente, inválido o expirado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "Token de autenticación requerido",
                                        "code": "UNAUTHORIZED",
                                    },
                                }
                            },
                        },
                        "403": {
                            "description": "Acceso denegado por intentar consultar un ticket perteneciente a otro usuario",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "No cuenta con los permisos necesarios para acceder a este ticket",
                                        "code": "FORBIDDEN",
                                    },
                                }
                            },
                        },
                        "404": {
                            "description": "Ticket no encontrado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "Ticket 'TICK-9999' no encontrado",
                                        "code": "TICKET_NOT_FOUND",
                                    },
                                }
                            },
                        },
                    },
                },
                "patch": {
                    "tags": ["Support"],
                    "summary": "Responder o actualizar el estado de un ticket de soporte",
                    "description": (
                        "Agrega una nueva respuesta y/o actualiza el estado del ticket. "
                        "Rechaza con 400 cualquier intento de modificar un ticket en estado 'cerrado'. "
                        "Un 'cliente' solo puede actualizar su propio ticket (agregar respuesta o cerrar); "
                        "un agente con rol 'soporte' puede actualizar cualquier ticket no cerrado."
                    ),
                    "operationId": "updateSupportTicket",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {
                            "name": "id",
                            "in": "path",
                            "required": True,
                            "description": "Identificador único del ticket a actualizar (ej. TICK-001).",
                            "schema": {"type": "string", "example": "TICK-001"},
                        }
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "$ref": "#/components/schemas/TicketUpdateRequest"
                                }
                            }
                        },
                    },
                    "responses": {
                        "200": {
                            "description": "Ticket actualizado exitosamente",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/TicketDetail"
                                    }
                                }
                            },
                        },
                        "400": {
                            "description": "El ticket se encuentra cerrado y no admite nuevas actualizaciones ni respuestas",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "No se pueden modificar tickets cerrados",
                                        "code": "TICKET_CLOSED",
                                    },
                                }
                            },
                        },
                        "401": {
                            "description": "Token JWT ausente, inválido o expirado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "Token de autenticación requerido",
                                        "code": "UNAUTHORIZED",
                                    },
                                }
                            },
                        },
                        "403": {
                            "description": "El usuario no posee permisos para modificar el ticket o aplicar el estado solicitado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "No cuenta con los permisos necesarios para modificar este ticket",
                                        "code": "FORBIDDEN",
                                    },
                                }
                            },
                        },
                        "404": {
                            "description": "Ticket no encontrado",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    },
                                    "example": {
                                        "detail": "Ticket 'TICK-9999' no encontrado",
                                        "code": "TICKET_NOT_FOUND",
                                    },
                                }
                            },
                        },
                        "422": {
                            "description": "Error de validación en el cuerpo de actualización",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/HTTPValidationError"
                                    }
                                }
                            },
                        },
                    },
                },
            },
        },
        "components": {
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "Token de acceso JWT enviado como Authorization: Bearer <access_token>",
                }
            },
            "schemas": {
                "UserRole": {
                    "type": "string",
                    "title": "UserRole",
                    "enum": ["cliente", "soporte"],
                    "description": "Rol autorizado del usuario dentro del sistema según auth_openapi.json.",
                },
                "TicketStatus": {
                    "type": "string",
                    "title": "TicketStatus",
                    "enum": ["abierto", "en_progreso", "resuelto", "cerrado"],
                    "description": "Estado del ciclo de vida del ticket de soporte.",
                },
                "TicketCreateRequest": {
                    "type": "object",
                    "title": "TicketCreateRequest",
                    "required": ["asunto", "descripcion"],
                    "additionalProperties": False,
                    "properties": {
                        "asunto": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 200,
                            "example": "Error de login",
                        },
                        "descripcion": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 4000,
                            "example": "No puedo acceder a mi cuenta",
                        },
                        "categoria": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 60,
                            "default": "general",
                            "example": "acceso",
                        },
                    },
                },
                "TicketUpdateRequest": {
                    "type": "object",
                    "title": "TicketUpdateRequest",
                    "additionalProperties": False,
                    "description": "Debe incluir al menos uno de los campos: respuesta o estado.",
                    "properties": {
                        "respuesta": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 4000,
                            "nullable": True,
                            "example": "Hemos revisado su incidencia y restablecido su sesión.",
                        },
                        "estado": {"$ref": "#/components/schemas/TicketStatus"},
                    },
                },
                "TicketReply": {
                    "type": "object",
                    "title": "TicketReply",
                    "required": [
                        "id",
                        "author_id",
                        "author_email",
                        "author_role",
                        "mensaje",
                        "created_at",
                    ],
                    "properties": {
                        "id": {"type": "string", "example": "REP-001"},
                        "author_id": {"type": "string", "example": "usr-soporte-001"},
                        "author_email": {
                            "type": "string",
                            "format": "email",
                            "example": "soporte_test@example.com",
                        },
                        "author_role": {"$ref": "#/components/schemas/UserRole"},
                        "mensaje": {
                            "type": "string",
                            "example": "Hemos revisado su incidencia y restablecido su sesión.",
                        },
                        "created_at": {
                            "type": "string",
                            "format": "date-time",
                            "example": "2026-12-22T20:15:00Z",
                        },
                    },
                },
                "TicketSummary": {
                    "type": "object",
                    "title": "TicketSummary",
                    "required": [
                        "id",
                        "asunto",
                        "categoria",
                        "estado",
                        "owner_id",
                        "owner_email",
                        "created_at",
                        "updated_at",
                    ],
                    "properties": {
                        "id": {"type": "string", "example": "TICK-001"},
                        "asunto": {"type": "string", "example": "Error de login"},
                        "categoria": {"type": "string", "example": "acceso"},
                        "estado": {"$ref": "#/components/schemas/TicketStatus"},
                        "owner_id": {"type": "string", "example": "usr-cliente-001"},
                        "owner_email": {
                            "type": "string",
                            "format": "email",
                            "example": "cliente_test@example.com",
                        },
                        "created_at": {
                            "type": "string",
                            "format": "date-time",
                            "example": "2026-12-22T20:00:00Z",
                        },
                        "updated_at": {
                            "type": "string",
                            "format": "date-time",
                            "example": "2026-12-22T20:00:00Z",
                        },
                    },
                },
                "TicketDetail": {
                    "type": "object",
                    "title": "TicketDetail",
                    "required": [
                        "id",
                        "asunto",
                        "categoria",
                        "estado",
                        "owner_id",
                        "owner_email",
                        "created_at",
                        "updated_at",
                        "descripcion",
                        "respuestas",
                    ],
                    "properties": {
                        "id": {"type": "string", "example": "TICK-001"},
                        "asunto": {"type": "string", "example": "Error de login"},
                        "categoria": {"type": "string", "example": "acceso"},
                        "estado": {"$ref": "#/components/schemas/TicketStatus"},
                        "owner_id": {"type": "string", "example": "usr-cliente-001"},
                        "owner_email": {
                            "type": "string",
                            "format": "email",
                            "example": "cliente_test@example.com",
                        },
                        "created_at": {
                            "type": "string",
                            "format": "date-time",
                            "example": "2026-12-22T20:00:00Z",
                        },
                        "updated_at": {
                            "type": "string",
                            "format": "date-time",
                            "example": "2026-12-22T20:15:00Z",
                        },
                        "descripcion": {
                            "type": "string",
                            "example": "No puedo acceder a mi cuenta",
                        },
                        "respuestas": {
                            "type": "array",
                            "items": {"$ref": "#/components/schemas/TicketReply"},
                        },
                    },
                },
                "TicketListResponse": {
                    "type": "object",
                    "title": "TicketListResponse",
                    "required": ["items", "total"],
                    "properties": {
                        "items": {
                            "type": "array",
                            "items": {"$ref": "#/components/schemas/TicketSummary"},
                        },
                        "total": {"type": "integer", "minimum": 0, "example": 1},
                    },
                },
                "ErrorResponse": {
                    "type": "object",
                    "title": "ErrorResponse",
                    "required": ["detail", "code"],
                    "properties": {
                        "detail": {
                            "type": "string",
                            "example": "No se pueden modificar tickets cerrados",
                        },
                        "code": {"type": "string", "example": "TICKET_CLOSED"},
                    },
                },
                "ValidationErrorItem": {
                    "type": "object",
                    "title": "ValidationErrorItem",
                    "required": ["loc", "msg", "type"],
                    "properties": {
                        "loc": {
                            "type": "array",
                            "items": {
                                "oneOf": [{"type": "string"}, {"type": "integer"}]
                            },
                        },
                        "msg": {"type": "string"},
                        "type": {"type": "string"},
                    },
                },
                "HTTPValidationError": {
                    "type": "object",
                    "title": "HTTPValidationError",
                    "required": ["detail"],
                    "properties": {
                        "detail": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/ValidationErrorItem"
                            },
                        }
                    },
                },
            },
        },
    }


def export_support_openapi(
    output_path: Path = Path("contracts/support_openapi.json"),
) -> Path:
    schema = build_support_openapi_spec()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(schema, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return output_path
