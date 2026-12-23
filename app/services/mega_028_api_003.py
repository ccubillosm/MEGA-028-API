import os
import threading
from datetime import datetime, timezone
from typing import Dict, List, Optional

import jwt
from fastapi.security import HTTPAuthorizationCredentials

from app.schemas.mega_028_api_003 import (
    TicketCreateRequest,
    TicketDetail,
    TicketInDB,
    TicketListResponse,
    TicketReply,
    TicketStatus,
    TicketSummary,
    TicketUpdateRequest,
    UserProfile,
    UserRole,
)
from backend.auth.schemas import TokenPayload
from backend.auth.service import AuthHTTPException, auth_service

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")
JWT_ALGORITHM = "HS256"

_CLIENT_FORBIDDEN_TARGET_STATUSES = {
    TicketStatus.EN_PROGRESO,
    TicketStatus.RESUELTO,
}


class SupportHTTPException(Exception):
    def __init__(self, status_code: int, detail: str, code: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.code = code


def authenticate_bearer_credentials(
    credentials: Optional[HTTPAuthorizationCredentials],
) -> UserProfile:
    """Valida el Bearer JWT con HS256, clave compartida y claim estándar sub."""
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

    try:
        raw_payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )
        payload = TokenPayload.model_validate(raw_payload)
    except Exception as exc:
        raise AuthHTTPException(
            status_code=401,
            detail="Token inválido o expirado",
            code="UNAUTHORIZED",
        ) from exc

    if payload.token_type != "access":
        raise AuthHTTPException(
            status_code=401,
            detail="Token inválido o expirado",
            code="UNAUTHORIZED",
        )

    try:
        return auth_service.get_user_profile(payload.sub)
    except AuthHTTPException as exc:
        raise AuthHTTPException(
            status_code=401,
            detail="Token inválido o expirado",
            code="UNAUTHORIZED",
        ) from exc


class TicketRepository:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._tickets: Dict[str, TicketInDB] = {}
        self._next_ticket_seq = 1
        self._next_reply_seq = 1
        self.reset_seed()

    def reset_seed(self) -> None:
        """Reinicia el repositorio en memoria con semilla determinista."""
        with self._lock:
            self._tickets.clear()
            cliente = auth_service.repository.get_by_email("cliente_test@example.com")
            cliente_id = cliente.id if cliente is not None else "usr-cliente-001"
            cliente_email = (
                cliente.email if cliente is not None else "cliente_test@example.com"
            )

            seed_open_time = datetime(2026, 12, 22, 20, 0, 0, tzinfo=timezone.utc)
            seed_closed_time = datetime(2026, 12, 20, 15, 0, 0, tzinfo=timezone.utc)

            seed_tickets = [
                TicketInDB(
                    id="TICK-001",
                    asunto="Error de login",
                    descripcion="No puedo acceder a mi cuenta",
                    categoria="acceso",
                    estado=TicketStatus.ABIERTO,
                    owner_id=cliente_id,
                    owner_email=cliente_email,
                    created_at=seed_open_time,
                    updated_at=seed_open_time,
                    respuestas=[],
                ),
                TicketInDB(
                    id="TICK-999",
                    asunto="Consulta histórica cerrada",
                    descripcion="Incidencia ya resuelta y cerrada definitivamente.",
                    categoria="general",
                    estado=TicketStatus.CERRADO,
                    owner_id=cliente_id,
                    owner_email=cliente_email,
                    created_at=seed_closed_time,
                    updated_at=seed_closed_time,
                    respuestas=[],
                ),
            ]
            for ticket in seed_tickets:
                self._tickets[ticket.id] = ticket

            self._next_ticket_seq = 2
            self._next_reply_seq = 1

    def next_ticket_id(self) -> str:
        with self._lock:
            while True:
                candidate = f"TICK-{self._next_ticket_seq:03d}"
                self._next_ticket_seq += 1
                if candidate not in self._tickets:
                    return candidate

    def next_reply_id(self) -> str:
        with self._lock:
            reply_id = f"REP-{self._next_reply_seq:03d}"
            self._next_reply_seq += 1
            return reply_id

    def create(self, ticket: TicketInDB) -> TicketInDB:
        with self._lock:
            stored = ticket.model_copy(deep=True)
            self._tickets[stored.id] = stored
            return stored.model_copy(deep=True)

    def save(self, ticket: TicketInDB) -> TicketInDB:
        with self._lock:
            stored = ticket.model_copy(deep=True)
            self._tickets[stored.id] = stored
            return stored.model_copy(deep=True)

    def get_by_id(self, ticket_id: str) -> Optional[TicketInDB]:
        with self._lock:
            ticket = self._tickets.get(ticket_id)
            return ticket.model_copy(deep=True) if ticket is not None else None

    def list_all(self, estado: Optional[TicketStatus] = None) -> List[TicketInDB]:
        with self._lock:
            items = list(self._tickets.values())
            if estado is not None:
                items = [t for t in items if t.estado == estado]
            items.sort(key=lambda t: (-t.created_at.timestamp(), t.id))
            return [t.model_copy(deep=True) for t in items]

    def list_by_owner(
        self, owner_id: str, estado: Optional[TicketStatus] = None
    ) -> List[TicketInDB]:
        with self._lock:
            items = [t for t in self._tickets.values() if t.owner_id == owner_id]
            if estado is not None:
                items = [t for t in items if t.estado == estado]
            items.sort(key=lambda t: (-t.created_at.timestamp(), t.id))
            return [t.model_copy(deep=True) for t in items]


class SupportService:
    def __init__(self, repository: Optional[TicketRepository] = None) -> None:
        self.repository = repository or TicketRepository()

    def create_ticket(
        self, payload: TicketCreateRequest, current_user: UserProfile
    ) -> TicketDetail:
        now = datetime.now(timezone.utc)
        ticket = TicketInDB(
            id=self.repository.next_ticket_id(),
            asunto=payload.asunto,
            descripcion=payload.descripcion,
            categoria=payload.categoria,
            estado=TicketStatus.ABIERTO,
            owner_id=current_user.id,
            owner_email=current_user.email,
            created_at=now,
            updated_at=now,
            respuestas=[],
        )
        saved = self.repository.create(ticket)
        return TicketDetail.model_validate(saved)

    def list_tickets(
        self, current_user: UserProfile, estado: Optional[TicketStatus] = None
    ) -> TicketListResponse:
        if current_user.role == UserRole.SOPORTE:
            tickets = self.repository.list_all(estado=estado)
        else:
            tickets = self.repository.list_by_owner(
                owner_id=current_user.id, estado=estado
            )

        return TicketListResponse(
            items=[TicketSummary.model_validate(t) for t in tickets],
            total=len(tickets),
        )

    def get_ticket_by_id(
        self, ticket_id: str, current_user: UserProfile
    ) -> TicketDetail:
        ticket = self.repository.get_by_id(ticket_id)
        if ticket is None:
            raise SupportHTTPException(
                status_code=404,
                detail=f"Ticket '{ticket_id}' no encontrado",
                code="TICKET_NOT_FOUND",
            )
        if (
            current_user.role == UserRole.CLIENTE
            and ticket.owner_id != current_user.id
        ):
            raise SupportHTTPException(
                status_code=403,
                detail="No cuenta con los permisos necesarios para acceder a este ticket",
                code="FORBIDDEN",
            )
        return TicketDetail.model_validate(ticket)

    def update_ticket(
        self,
        ticket_id: str,
        payload: TicketUpdateRequest,
        current_user: UserProfile,
    ) -> TicketDetail:
        # 1) Búsqueda por ID (404)
        ticket = self.repository.get_by_id(ticket_id)
        if ticket is None:
            raise SupportHTTPException(
                status_code=404,
                detail=f"Ticket '{ticket_id}' no encontrado",
                code="TICKET_NOT_FOUND",
            )

        # 2) Control de acceso por propietario/rol (403)
        if (
            current_user.role == UserRole.CLIENTE
            and ticket.owner_id != current_user.id
        ):
            raise SupportHTTPException(
                status_code=403,
                detail="No cuenta con los permisos necesarios para modificar este ticket",
                code="FORBIDDEN",
            )

        # 3) Inmutabilidad de tickets cerrados (400)
        if ticket.estado == TicketStatus.CERRADO:
            raise SupportHTTPException(
                status_code=400,
                detail="No se pueden modificar tickets cerrados",
                code="TICKET_CLOSED",
            )

        # 4) Validación de transición permitida por rol (403)
        if (
            current_user.role == UserRole.CLIENTE
            and payload.estado in _CLIENT_FORBIDDEN_TARGET_STATUSES
        ):
            raise SupportHTTPException(
                status_code=403,
                detail="No cuenta con los permisos necesarios para asignar este estado al ticket",
                code="FORBIDDEN",
            )

        now = datetime.now(timezone.utc)
        if payload.respuesta is not None:
            reply = TicketReply(
                id=self.repository.next_reply_id(),
                author_id=current_user.id,
                author_email=current_user.email,
                author_role=current_user.role,
                mensaje=payload.respuesta,
                created_at=now,
            )
            ticket.respuestas.append(reply)

        if payload.estado is not None:
            ticket.estado = payload.estado

        ticket.updated_at = now
        saved = self.repository.save(ticket)
        return TicketDetail.model_validate(saved)


ticket_repository = TicketRepository()
support_service = SupportService(repository=ticket_repository)
