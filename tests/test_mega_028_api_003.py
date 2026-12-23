import hashlib
import json
import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routers.mega_028_api_003 import (
    export_support_openapi,
    router as support_router,
)
from app.services.mega_028_api_003 import ticket_repository
from backend.auth.schemas import UserInDB, UserRole
from backend.auth.service import auth_service, hash_password

test_app = FastAPI(title="MEGA-028-API-003 Test App", version="1.0.0")
test_app.include_router(support_router)

client = TestClient(test_app)

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")
JWT_ALGORITHM = "HS256"


def _issue_access_token(user_id: str, email: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "token_type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=15)).timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def _issue_refresh_token(user_id: str, email: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "token_type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=7)).timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


@pytest.fixture(autouse=True)
def reset_ticket_repo():
    ticket_repository.reset_seed()
    yield
    ticket_repository.reset_seed()


@pytest.fixture()
def cliente_1_headers() -> dict:
    user = auth_service.repository.get_by_email("cliente_test@example.com")
    assert user is not None
    token = _issue_access_token(user.id, user.email, user.role.value)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def soporte_headers() -> dict:
    user = auth_service.repository.get_by_email("soporte_test@example.com")
    assert user is not None
    token = _issue_access_token(user.id, user.email, user.role.value)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def cliente_2_headers() -> dict:
    email = "cliente_2@empresa.com"
    user_id = "usr-cliente-002"
    existing = auth_service.repository.get_by_id(user_id)
    if existing is None:
        user = UserInDB(
            id=user_id,
            email=email,
            full_name="Cliente Dos",
            role=UserRole.CLIENTE,
            hashed_password=hash_password("Password123!"),
            is_active=True,
        )
        auth_service.repository._users_by_email[email.lower()] = user
        auth_service.repository._users_by_id[user_id] = user
    token = _issue_access_token(user_id, email, UserRole.CLIENTE.value)
    return {"Authorization": f"Bearer {token}"}


def test_create_ticket_happy_path(cliente_1_headers: dict):
    resp = client.post(
        "/api/support/tickets",
        json={
            "asunto": "Error de login",
            "descripcion": "No puedo acceder a mi cuenta",
            "categoria": "acceso",
        },
        headers=cliente_1_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"].startswith("TICK-")
    assert data["estado"] == "abierto"
    assert data["asunto"] == "Error de login"
    assert data["descripcion"] == "No puedo acceder a mi cuenta"
    assert data["categoria"] == "acceso"
    assert data["owner_email"] == "cliente_test@example.com"
    assert data["respuestas"] == []

    stored = ticket_repository.get_by_id(data["id"])
    assert stored is not None
    assert stored.owner_email == "cliente_test@example.com"


def test_create_ticket_default_categoria(cliente_1_headers: dict):
    resp = client.post(
        "/api/support/tickets",
        json={"asunto": "Duda general", "descripcion": "Consulta sobre mi plan"},
        headers=cliente_1_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["categoria"] == "general"


def test_create_ticket_validation_errors(cliente_1_headers: dict):
    # Falta descripción
    resp = client.post(
        "/api/support/tickets",
        json={"asunto": "Solo asunto"},
        headers=cliente_1_headers,
    )
    assert resp.status_code == 422

    # Espacios en blanco
    resp_blank = client.post(
        "/api/support/tickets",
        json={"asunto": "   ", "descripcion": "Texto válido"},
        headers=cliente_1_headers,
    )
    assert resp_blank.status_code == 422

    # Campo extra prohibido
    resp_extra = client.post(
        "/api/support/tickets",
        json={
            "asunto": "Asunto",
            "descripcion": "Desc",
            "estado": "cerrado",
        },
        headers=cliente_1_headers,
    )
    assert resp_extra.status_code == 422


def test_list_tickets_unauthorized_without_token():
    resp = client.get("/api/support/tickets")
    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == "UNAUTHORIZED"
    assert "detail" in body


def test_list_tickets_rejects_refresh_and_invalid_tokens():
    user = auth_service.repository.get_by_email("cliente_test@example.com")
    assert user is not None
    refresh_tok = _issue_refresh_token(user.id, user.email, user.role.value)

    resp_refresh = client.get(
        "/api/support/tickets",
        headers={"Authorization": f"Bearer {refresh_tok}"},
    )
    assert resp_refresh.status_code == 401
    assert resp_refresh.json()["code"] == "UNAUTHORIZED"

    resp_bad = client.get(
        "/api/support/tickets",
        headers={"Authorization": "Bearer token-invalido"},
    )
    assert resp_bad.status_code == 401
    assert resp_bad.json()["code"] == "UNAUTHORIZED"


def test_list_tickets_isolation_and_status_filter(
    cliente_1_headers: dict,
    cliente_2_headers: dict,
    soporte_headers: dict,
):
    # Cliente 2 crea un ticket propio
    create_resp = client.post(
        "/api/support/tickets",
        json={"asunto": "Ticket C2", "descripcion": "Incidencia privada de cliente 2"},
        headers=cliente_2_headers,
    )
    assert create_resp.status_code == 201
    c2_ticket_id = create_resp.json()["id"]

    # Cliente 1 solo ve sus propios tickets (TICK-001, TICK-999)
    list_c1 = client.get("/api/support/tickets", headers=cliente_1_headers)
    assert list_c1.status_code == 200
    c1_ids = {item["id"] for item in list_c1.json()["items"]}
    assert "TICK-001" in c1_ids
    assert "TICK-999" in c1_ids
    assert c2_ticket_id not in c1_ids

    # Cliente 2 solo ve su propio ticket
    list_c2 = client.get("/api/support/tickets", headers=cliente_2_headers)
    assert list_c2.status_code == 200
    assert list_c2.json()["total"] == 1
    assert list_c2.json()["items"][0]["id"] == c2_ticket_id

    # Soporte ve todos los tickets
    list_sup = client.get("/api/support/tickets", headers=soporte_headers)
    assert list_sup.status_code == 200
    sup_ids = {item["id"] for item in list_sup.json()["items"]}
    assert {"TICK-001", "TICK-999", c2_ticket_id}.issubset(sup_ids)

    # Filtro por estado
    list_open = client.get(
        "/api/support/tickets?estado=abierto", headers=cliente_1_headers
    )
    assert list_open.status_code == 200
    assert all(item["estado"] == "abierto" for item in list_open.json()["items"])

    # Estado inválido -> 422
    list_invalid = client.get(
        "/api/support/tickets?estado=desconocido", headers=cliente_1_headers
    )
    assert list_invalid.status_code == 422


def test_get_ticket_by_id_rbac_and_not_found(
    cliente_1_headers: dict,
    cliente_2_headers: dict,
    soporte_headers: dict,
):
    # Dueño puede ver su ticket
    resp_owner = client.get("/api/support/tickets/TICK-001", headers=cliente_1_headers)
    assert resp_owner.status_code == 200
    assert resp_owner.json()["id"] == "TICK-001"

    # Soporte puede ver cualquier ticket
    resp_soporte = client.get("/api/support/tickets/TICK-001", headers=soporte_headers)
    assert resp_soporte.status_code == 200
    assert resp_soporte.json()["id"] == "TICK-001"

    # Otro cliente recibe 403 Forbidden
    resp_other = client.get("/api/support/tickets/TICK-001", headers=cliente_2_headers)
    assert resp_other.status_code == 403
    assert resp_other.json() == {
        "detail": "No cuenta con los permisos necesarios para acceder a este ticket",
        "code": "FORBIDDEN",
    }

    # Inexistente -> 404
    resp_404 = client.get("/api/support/tickets/TICK-4040", headers=soporte_headers)
    assert resp_404.status_code == 404
    assert resp_404.json()["code"] == "TICKET_NOT_FOUND"


def test_patch_closed_ticket_returns_400(soporte_headers: dict, cliente_1_headers: dict):
    resp = client.patch(
        "/api/support/tickets/TICK-999",
        json={"respuesta": "Intento de reapertura"},
        headers=soporte_headers,
    )
    assert resp.status_code == 400
    assert resp.json() == {
        "detail": "No se pueden modificar tickets cerrados",
        "code": "TICKET_CLOSED",
    }

    # El ticket cerrado no sufrió modificaciones
    detail = client.get("/api/support/tickets/TICK-999", headers=cliente_1_headers)
    assert detail.status_code == 200
    assert detail.json()["estado"] == "cerrado"
    assert detail.json()["respuestas"] == []


def test_patch_lifecycle_and_rbac_rules(
    cliente_1_headers: dict,
    cliente_2_headers: dict,
    soporte_headers: dict,
):
    # Otro cliente no puede modificar ticket ajeno (403)
    resp_foreign = client.patch(
        "/api/support/tickets/TICK-001",
        json={"respuesta": "Mensaje intruso"},
        headers=cliente_2_headers,
    )
    assert resp_foreign.status_code == 403
    assert resp_foreign.json()["code"] == "FORBIDDEN"

    # Cliente no puede asignar estados operativos de agente (en_progreso, resuelto)
    for forbidden_state in ("en_progreso", "resuelto"):
        resp_forbidden_state = client.patch(
            "/api/support/tickets/TICK-001",
            json={"estado": forbidden_state},
            headers=cliente_1_headers,
        )
        assert resp_forbidden_state.status_code == 403
        assert resp_forbidden_state.json()["code"] == "FORBIDDEN"

    # Payload vacío -> 422
    resp_empty = client.patch(
        "/api/support/tickets/TICK-001",
        json={},
        headers=soporte_headers,
    )
    assert resp_empty.status_code == 422

    # Soporte transiciona abierto -> en_progreso con respuesta
    r1 = client.patch(
        "/api/support/tickets/TICK-001",
        json={"respuesta": "Estamos investigando el caso.", "estado": "en_progreso"},
        headers=soporte_headers,
    )
    assert r1.status_code == 200
    assert r1.json()["estado"] == "en_progreso"
    assert len(r1.json()["respuestas"]) == 1
    assert r1.json()["respuestas"][0]["author_role"] == "soporte"

    # Cliente agrega respuesta en su propio ticket
    r2 = client.patch(
        "/api/support/tickets/TICK-001",
        json={"respuesta": "Gracias, quedo atento."},
        headers=cliente_1_headers,
    )
    assert r2.status_code == 200
    assert len(r2.json()["respuestas"]) == 2
    assert r2.json()["respuestas"][1]["author_role"] == "cliente"

    # Soporte pasa a resuelto
    r3 = client.patch(
        "/api/support/tickets/TICK-001",
        json={"respuesta": "Problema corregido.", "estado": "resuelto"},
        headers=soporte_headers,
    )
    assert r3.status_code == 200
    assert r3.json()["estado"] == "resuelto"

    # Cliente puede cerrar su propio ticket
    r4 = client.patch(
        "/api/support/tickets/TICK-001",
        json={"estado": "cerrado"},
        headers=cliente_1_headers,
    )
    assert r4.status_code == 200
    assert r4.json()["estado"] == "cerrado"

    # Una vez cerrado, ningún PATCH procede (400)
    r5 = client.patch(
        "/api/support/tickets/TICK-001",
        json={"respuesta": "Mensaje tardío"},
        headers=soporte_headers,
    )
    assert r5.status_code == 400
    assert r5.json()["code"] == "TICKET_CLOSED"

    # Ticket inexistente -> 404
    r_404 = client.patch(
        "/api/support/tickets/TICK-9999",
        json={"respuesta": "Hola"},
        headers=soporte_headers,
    )
    assert r_404.status_code == 404
    assert r_404.json()["code"] == "TICKET_NOT_FOUND"


def test_support_openapi_contract_and_upstream_integrity():
    contract_path = Path("contracts/support_openapi.json")
    assert contract_path.exists()
    spec = json.loads(contract_path.read_text(encoding="utf-8"))

    assert spec["openapi"] == "3.0.3"
    assert "BearerAuth" in spec["components"]["securitySchemes"]
    assert "/api/support/tickets" in spec["paths"]
    assert "/api/support/tickets/{id}" in spec["paths"]

    post_op = spec["paths"]["/api/support/tickets"]["post"]
    get_list_op = spec["paths"]["/api/support/tickets"]["get"]
    get_detail_op = spec["paths"]["/api/support/tickets/{id}"]["get"]
    patch_op = spec["paths"]["/api/support/tickets/{id}"]["patch"]

    assert {"201", "401", "422"}.issubset(post_op["responses"].keys())
    assert {"200", "401", "422"}.issubset(get_list_op["responses"].keys())
    assert {"200", "401", "403", "404"}.issubset(get_detail_op["responses"].keys())
    assert {"200", "400", "401", "403", "404", "422"}.issubset(
        patch_op["responses"].keys()
    )

    # Verificar integridad SHA-256 del contrato upstream auth_openapi.json
    auth_contract = Path("services/MEGA-028-API-003/contracts/auth_openapi.json")
    assert auth_contract.exists()
    actual_sha = hashlib.sha256(auth_contract.read_bytes()).hexdigest()
    assert actual_sha == "e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85"

    # Verificar que export_support_openapi coincide exactamente con el archivo en disco
    tmp_out = Path("contracts/.tmp_support_check.json")
    try:
        export_support_openapi(tmp_out)
        assert json.loads(tmp_out.read_text(encoding="utf-8")) == spec
    finally:
        if tmp_out.exists():
            tmp_out.unlink()
