"""E2E tests for Support Tickets API, Frontend server connectivity, and data-testid traceability."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
CLIENTE_CREDS = {"email": "cliente_test@example.com", "password": "Password123!"}
SOPORTE_CREDS = {"email": "soporte_test@example.com", "password": "Soporte123!"}

REQUIRED_PORTAL_TESTIDS = (
    # Auth / Login
    "login-page",
    "login-email-input",
    "login-password-input",
    "login-submit-btn",
    # Header / Navigation
    "portal-header",
    "user-profile-badge",
    "logout-btn",
    # Invoices
    "invoices-page",
    "filter-start-date",
    "filter-end-date",
    "filter-status-select",
    "filter-apply-btn",
    "filter-reset-btn",
    "invoices-table",
    "invoice-detail-modal",
    "invoice-detail-download-btn",
    # Support
    "support-page",
    "support-role-badge",
    "ticket-form",
    "ticket-asunto-input",
    "ticket-categoria-select",
    "ticket-mensaje-input",
    "ticket-submit-btn",
    "ticket-filter-status",
    "tickets-table",
    "ticket-detail-panel",
    "ticket-detail-status",
    "ticket-detail-history",
    "ticket-reply-form",
    "ticket-reply-input",
    "ticket-close-btn",
)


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


def _login(backend_server: str, creds: dict[str, str]) -> str:
    status, _headers, body = _http_request(
        f"{backend_server}/api/auth/login",
        method="POST",
        payload=creds,
    )
    assert status == 200, (
        f"Login falló para {creds['email']}: HTTP {status} {body.decode('utf-8', 'ignore')}"
    )
    return json.loads(body.decode("utf-8"))["access_token"]


@pytest.mark.e2e
def test_support_ticket_full_lifecycle(backend_server: str) -> None:
    """Flujo E2E support_openapi.json: crear, listar filtrado, responder, cerrar e inmutabilidad."""
    # Sin token -> 401
    status, _headers, _body = _http_request(f"{backend_server}/api/support/tickets")
    assert status == 401

    cliente_token = _login(backend_server, CLIENTE_CREDS)
    soporte_token = _login(backend_server, SOPORTE_CREDS)

    # Validación 422 sin campos obligatorios
    status, _headers, _body = _http_request(
        f"{backend_server}/api/support/tickets",
        method="POST",
        payload={"asunto": "Solo asunto"},
        token=cliente_token,
    )
    assert status == 422

    # Creación de ticket -> 201 abierto
    status, _headers, body = _http_request(
        f"{backend_server}/api/support/tickets",
        method="POST",
        payload={
            "asunto": "Falla al descargar comprobante",
            "descripcion": "Necesito validar la factura FAC-2023-0001 en PDF.",
            "categoria": "facturacion",
        },
        token=cliente_token,
    )
    assert status == 201, f"Esperado 201, obtenido {status}: {body.decode('utf-8', 'ignore')}"
    created = json.loads(body.decode("utf-8"))
    for field in (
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
    ):
        assert field in created
    ticket_id = created["id"]
    assert created["estado"] == "abierto"
    assert created["respuestas"] == []

    # Listado filtrado por estado=abierto
    status, _headers, body = _http_request(
        f"{backend_server}/api/support/tickets?estado=abierto",
        token=cliente_token,
    )
    assert status == 200
    ticket_list = json.loads(body.decode("utf-8"))
    assert "items" in ticket_list and "total" in ticket_list
    assert any(t["id"] == ticket_id for t in ticket_list["items"])
    assert all(t["estado"] == "abierto" for t in ticket_list["items"])

    # Detalle de ticket inexistente -> 404
    status, _headers, _body = _http_request(
        f"{backend_server}/api/support/tickets/TICK-9999",
        token=cliente_token,
    )
    assert status == 404

    # Cliente no puede mover estado a en_progreso -> 403
    status, _headers, _body = _http_request(
        f"{backend_server}/api/support/tickets/{ticket_id}",
        method="PATCH",
        payload={"estado": "en_progreso"},
        token=cliente_token,
    )
    assert status == 403

    # Soporte responde y actualiza estado -> 200
    status, _headers, body = _http_request(
        f"{backend_server}/api/support/tickets/{ticket_id}",
        method="PATCH",
        payload={
            "respuesta": "Revisamos tu comprobante y confirmamos disponibilidad.",
            "estado": "resuelto",
        },
        token=soporte_token,
    )
    assert status == 200
    updated = json.loads(body.decode("utf-8"))
    assert updated["estado"] == "resuelto"
    assert len(updated["respuestas"]) == 1
    assert updated["respuestas"][0]["author_role"] == "soporte"

    # Cliente cierra su propio ticket -> 200
    status, _headers, body = _http_request(
        f"{backend_server}/api/support/tickets/{ticket_id}",
        method="PATCH",
        payload={"estado": "cerrado"},
        token=cliente_token,
    )
    assert status == 200
    closed = json.loads(body.decode("utf-8"))
    assert closed["estado"] == "cerrado"

    # Inmutabilidad de tickets cerrados -> 400 TICKET_CLOSED
    status, _headers, body = _http_request(
        f"{backend_server}/api/support/tickets/{ticket_id}",
        method="PATCH",
        payload={"respuesta": "Intento sobre ticket cerrado"},
        token=soporte_token,
    )
    assert status == 400
    err = json.loads(body.decode("utf-8"))
    assert err.get("code") == "TICKET_CLOSED"


@pytest.mark.e2e
def test_frontend_server_responds_html(frontend_server: str) -> None:
    """Verifica que el servidor frontend sirva la aplicación React/Vite real y no el placeholder."""
    status, headers, body = _http_request(frontend_server, accept="text/html")
    assert status == 200
    content_type = headers.get("content-type", headers.get("Content-Type", ""))
    assert "text/html" in content_type.lower()
    html = body.decode("utf-8", errors="ignore")
    assert "<html" in html.lower() and "<title>" in html.lower()
    assert "Application Ready" not in html, (
        "El servidor frontend está devolviendo el placeholder estático 'Application Ready' "
        "en lugar del bundle React/Vite."
    )
    assert 'id="root"' in html, "Falta el contenedor React id=\"root\" en el HTML servido."
    assert "/src/main.tsx" in html or "/assets/" in html, (
        "El HTML servido no referencia el punto de entrada de React/Vite (/src/main.tsx o /assets/)."
    )


@pytest.mark.e2e
def test_frontend_source_preserves_required_data_testids() -> None:
    """Verifica trazabilidad de atributos data-testid en el portal React montado."""
    src_dir = ROOT_DIR / "services" / "frontend" / "frontend" / "src"
    assert src_dir.is_dir(), f"Directorio fuente React no encontrado: {src_dir}"

    combined_source = "\n".join(
        p.read_text(encoding="utf-8", errors="ignore")
        for p in sorted(src_dir.rglob("*.tsx"))
        if "__tests__" not in p.parts
    )
    missing = [tid for tid in REQUIRED_PORTAL_TESTIDS if tid not in combined_source]
    assert not missing, f"data-testid faltantes en services/frontend/frontend/src: {missing}"
