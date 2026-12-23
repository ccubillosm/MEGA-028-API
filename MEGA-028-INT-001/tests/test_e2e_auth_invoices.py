"""E2E tests for Auth (JWT + RBAC) and Invoices (list, detail, PDF receipt)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

import pytest

CLIENTE_CREDS = {"email": "cliente_test@example.com", "password": "Password123!"}
SOPORTE_CREDS = {"email": "soporte_test@example.com", "password": "Soporte123!"}


def _http_request(
    url: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    token: str | None = None,
    accept: str = "application/json",
) -> tuple[int, dict[str, str], bytes]:
    headers: dict[str, str] = {"Accept": accept}
    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, dict(resp.headers.items()), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers.items()), exc.read()


def _login(backend_server: str, creds: dict[str, str]) -> dict[str, Any]:
    status, _headers, body = _http_request(
        f"{backend_server}/api/auth/login",
        method="POST",
        payload=creds,
    )
    assert status == 200, (
        f"Login falló para {creds['email']}: HTTP {status} {body.decode('utf-8', 'ignore')}"
    )
    data = json.loads(body.decode("utf-8"))
    for field in ("access_token", "refresh_token", "token_type", "expires_in"):
        assert field in data, f"Campo requerido '{field}' ausente en TokenResponse"
    assert data["token_type"] == "bearer"
    assert isinstance(data["expires_in"], int) and data["expires_in"] > 0
    return data


@pytest.mark.e2e
def test_auth_login_invalid_credentials_returns_401(backend_server: str) -> None:
    """POST /api/auth/login rechaza credenciales inválidas con 401."""
    status, _headers, body = _http_request(
        f"{backend_server}/api/auth/login",
        method="POST",
        payload={"email": "cliente_test@example.com", "password": "WrongPassword!"},
    )
    assert status == 401, f"Esperado 401, obtenido {status}: {body.decode('utf-8', 'ignore')}"
    err = json.loads(body.decode("utf-8"))
    assert "detail" in err and "code" in err


@pytest.mark.e2e
def test_auth_login_refresh_me_and_rbac_flow(backend_server: str) -> None:
    """Flujo completo auth_openapi.json: login, refresh, me y soporte/check."""
    cliente_tokens = _login(backend_server, CLIENTE_CREDS)
    soporte_tokens = _login(backend_server, SOPORTE_CREDS)

    # /api/auth/me sin token -> 401
    status, _headers, _body = _http_request(f"{backend_server}/api/auth/me")
    assert status == 401

    # /api/auth/me con token cliente -> 200 UserResponse sin hash ni contraseña
    status, _headers, body = _http_request(
        f"{backend_server}/api/auth/me",
        token=cliente_tokens["access_token"],
    )
    assert status == 200
    profile = json.loads(body.decode("utf-8"))
    for field in ("id", "email", "full_name", "role", "is_active"):
        assert field in profile
    assert profile["email"] == CLIENTE_CREDS["email"]
    assert profile["role"] == "cliente"
    assert "password" not in profile and "hashed_password" not in profile

    # /api/auth/refresh válido -> 200 nuevo par de tokens
    status, _headers, body = _http_request(
        f"{backend_server}/api/auth/refresh",
        method="POST",
        payload={"refresh_token": cliente_tokens["refresh_token"]},
    )
    assert status == 200
    refreshed = json.loads(body.decode("utf-8"))
    assert refreshed["access_token"] and refreshed["refresh_token"]
    assert refreshed["token_type"] == "bearer"

    # /api/auth/refresh inválido -> 401
    status, _headers, _body = _http_request(
        f"{backend_server}/api/auth/refresh",
        method="POST",
        payload={"refresh_token": "token-invalido"},
    )
    assert status == 401

    # RBAC /api/auth/soporte/check según auth_openapi.json
    status, _headers, _body = _http_request(f"{backend_server}/api/auth/soporte/check")
    assert status == 401

    status, _headers, _body = _http_request(
        f"{backend_server}/api/auth/soporte/check",
        token=cliente_tokens["access_token"],
    )
    assert status == 403

    status, _headers, body = _http_request(
        f"{backend_server}/api/auth/soporte/check",
        token=soporte_tokens["access_token"],
    )
    assert status == 200
    check = json.loads(body.decode("utf-8"))
    for field in ("authorized", "email", "role", "message"):
        assert field in check
    assert check["authorized"] is True
    assert check["role"] == "soporte"


@pytest.mark.e2e
def test_invoices_filtered_query_detail_and_pdf_receipt(backend_server: str) -> None:
    """Flujo completo invoices_openapi.json: listado filtrado, detalle, aislamiento y PDF."""
    # Sin token -> 401
    status, _headers, _body = _http_request(f"{backend_server}/api/invoices")
    assert status == 401

    cliente_tokens = _login(backend_server, CLIENTE_CREDS)
    token = cliente_tokens["access_token"]

    # Listado filtrado por estado y rango de fechas
    query = urllib.parse.urlencode(
        {
            "page": 1,
            "limit": 10,
            "status": "PAID",
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
        }
    )
    status, _headers, body = _http_request(
        f"{backend_server}/api/invoices?{query}",
        token=token,
    )
    assert status == 200
    listing = json.loads(body.decode("utf-8"))
    assert "items" in listing and "pagination" in listing
    assert len(listing["items"]) >= 1
    for inv in listing["items"]:
        for field in (
            "id",
            "invoice_number",
            "owner_id",
            "issue_date",
            "due_date",
            "status",
            "currency",
            "total_amount",
        ):
            assert field in inv
        assert inv["status"] == "PAID"

    # Rango de fechas inválido -> 422
    bad_query = urllib.parse.urlencode(
        {"start_date": "2024-12-31", "end_date": "2024-01-01"}
    )
    status, _headers, _body = _http_request(
        f"{backend_server}/api/invoices?{bad_query}",
        token=token,
    )
    assert status == 422

    # Detalle de factura propia
    invoice_id = listing["items"][0]["id"]
    status, _headers, body = _http_request(
        f"{backend_server}/api/invoices/{invoice_id}",
        token=token,
    )
    assert status == 200
    detail = json.loads(body.decode("utf-8"))
    for field in ("tax_amount", "net_amount", "items"):
        assert field in detail
    assert detail["id"] == invoice_id
    assert len(detail["items"]) >= 1

    # Descarga real de comprobante PDF
    status, headers, pdf_bytes = _http_request(
        f"{backend_server}/api/invoices/{invoice_id}/receipt",
        token=token,
        accept="application/pdf",
    )
    assert status == 200
    content_type = headers.get("content-type", headers.get("Content-Type", ""))
    assert "application/pdf" in content_type.lower()
    content_disp = headers.get(
        "content-disposition", headers.get("Content-Disposition", "")
    )
    assert f"factura_{invoice_id}.pdf" in content_disp
    assert pdf_bytes.startswith(b"%PDF-"), "La respuesta de receipt no es un PDF válido"

    # Factura de otro titular -> 403
    status, _headers, _body = _http_request(
        f"{backend_server}/api/invoices/2001",
        token=token,
    )
    assert status == 403

    # Factura inexistente -> 404
    status, _headers, _body = _http_request(
        f"{backend_server}/api/invoices/INEXISTENTE-999",
        token=token,
    )
    assert status == 404
