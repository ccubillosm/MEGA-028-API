import hashlib
import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from app.routers.mega_028_api_002 import router as invoices_router
from app.schemas.mega_028_api_002 import ErrorResponse
from backend.auth import AuthHTTPException, auth_router

test_app = FastAPI(title="MEGA-028-API-002 Test App", version="1.0.0")
test_app.include_router(auth_router)
test_app.include_router(invoices_router)


@test_app.exception_handler(AuthHTTPException)
async def _auth_exc_handler(request: Request, exc: AuthHTTPException) -> JSONResponse:
    body = ErrorResponse(
        detail=exc.detail, code=exc.code, status_code=exc.status_code
    )
    return JSONResponse(status_code=exc.status_code, content=body.model_dump())


@test_app.exception_handler(RequestValidationError)
async def _val_exc_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    body = ErrorResponse(
        detail="Error de validación en la solicitud",
        code="VALIDATION_ERROR",
        status_code=422,
    )
    return JSONResponse(status_code=422, content=body.model_dump())


client = TestClient(test_app)

EXPECTED_AUTH_OPENAPI_SHA256 = (
    "e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85"
)


def _login(email: str, password: str) -> dict:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()


def _auth_headers(email: str = "cliente_test@example.com", password: str = "Password123!") -> dict:
    tokens = _login(email, password)
    return {"Authorization": f"Bearer {tokens['access_token']}"}


def test_list_invoices_filtered_and_paginated_happy_path():
    headers = _auth_headers()
    me = client.get("/api/auth/me", headers=headers).json()

    resp = client.get(
        "/api/invoices",
        params={
            "page": 1,
            "limit": 10,
            "status": "PAID",
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
        },
        headers=headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "items" in body and "pagination" in body
    assert body["pagination"]["page"] == 1
    assert body["pagination"]["limit"] == 10
    assert body["pagination"]["total_items"] == 2
    assert body["pagination"]["total_pages"] == 1
    assert len(body["items"]) == 2
    for inv in body["items"]:
        assert inv["owner_id"] == me["id"]
        assert inv["status"] == "PAID"
        assert "2023-01-01" <= inv["issue_date"] <= "2023-12-31"
        assert inv["id"] != "2001"

    # Orden determinista descendente por issue_date
    assert body["items"][0]["id"] == "1002"
    assert body["items"][1]["id"] == "1001"

    # Paginación página 2 con limit=1
    page2_resp = client.get(
        "/api/invoices",
        params={
            "page": 2,
            "limit": 1,
            "status": "PAID",
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
        },
        headers=headers,
    )
    assert page2_resp.status_code == 200
    page2 = page2_resp.json()
    assert page2["pagination"] == {
        "page": 2,
        "limit": 1,
        "total_items": 2,
        "total_pages": 2,
    }
    assert len(page2["items"]) == 1
    assert page2["items"][0]["id"] == "1001"


def test_get_invoice_detail_happy_path():
    headers = _auth_headers()
    resp = client.get("/api/invoices/1001", headers=headers)
    assert resp.status_code == 200
    detail = resp.json()
    assert detail["id"] == "1001"
    assert detail["invoice_number"] == "FAC-2023-0001"
    assert detail["status"] == "PAID"
    assert detail["net_amount"] == "150.00"
    assert detail["tax_amount"] == "28.50"
    assert detail["total_amount"] == "178.50"
    assert isinstance(detail["items"], list) and len(detail["items"]) == 1


def test_download_invoice_receipt_pdf_valid():
    headers = _auth_headers()
    resp = client.get("/api/invoices/1001/receipt", headers=headers)
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert (
        resp.headers["content-disposition"]
        == 'attachment; filename="factura_1001.pdf"'
    )
    pdf_bytes = resp.content
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert pdf_bytes.rstrip().endswith(b"%%EOF")
    assert b"FAC-2023-0001" in pdf_bytes
    assert b"cliente_test@example.com" in pdf_bytes
    assert b"178.50" in pdf_bytes
    assert b"xref" in pdf_bytes


def test_unauthenticated_and_invalid_token_return_401():
    for path in ("/api/invoices", "/api/invoices/1001", "/api/invoices/1001/receipt"):
        resp = client.get(path)
        assert resp.status_code == 401
        body = resp.json()
        assert body["status_code"] == 401
        assert "detail" in body and "code" in body

        bad_resp = client.get(
            path, headers={"Authorization": "Bearer token.invalido.jwt"}
        )
        assert bad_resp.status_code == 401
        bad_body = bad_resp.json()
        assert bad_body["status_code"] == 401
        assert bad_body["code"] == "INVALID_TOKEN"


def test_owner_isolation_returns_403_and_excludes_from_list():
    headers = _auth_headers()

    list_resp = client.get("/api/invoices", headers=headers)
    assert list_resp.status_code == 200
    ids = [inv["id"] for inv in list_resp.json()["items"]]
    assert "2001" not in ids

    for path in ("/api/invoices/2001", "/api/invoices/2001/receipt"):
        resp = client.get(path, headers=headers)
        assert resp.status_code == 403
        body = resp.json()
        assert body["code"] == "FORBIDDEN_INVOICE_ACCESS"
        assert body["status_code"] == 403


def test_nonexistent_invoice_returns_404():
    headers = _auth_headers()
    for path in ("/api/invoices/999999", "/api/invoices/999999/receipt"):
        resp = client.get(path, headers=headers)
        assert resp.status_code == 404
        body = resp.json()
        assert body["code"] == "INVOICE_NOT_FOUND"
        assert body["status_code"] == 404


def test_invalid_query_params_return_422():
    headers = _auth_headers()

    range_resp = client.get(
        "/api/invoices",
        params={"start_date": "2023-12-31", "end_date": "2023-01-01"},
        headers=headers,
    )
    assert range_resp.status_code == 422
    assert range_resp.json()["code"] == "INVALID_DATE_RANGE"
    assert range_resp.json()["status_code"] == 422

    page_resp = client.get("/api/invoices", params={"page": 0}, headers=headers)
    assert page_resp.status_code == 422


def test_invoices_openapi_contract_compliance():
    contract_path = Path("contracts/invoices_openapi.json")
    assert contract_path.exists()
    data = json.loads(contract_path.read_text(encoding="utf-8"))
    assert data["openapi"].startswith("3.")
    assert "BearerAuth" in data["components"]["securitySchemes"]

    for route in ("/api/invoices", "/api/invoices/{id}", "/api/invoices/{id}/receipt"):
        assert route in data["paths"]

    assert set(data["paths"]["/api/invoices"]["get"]["responses"].keys()) >= {
        "200",
        "401",
        "422",
    }
    assert set(data["paths"]["/api/invoices/{id}"]["get"]["responses"].keys()) >= {
        "200",
        "401",
        "403",
        "404",
    }
    receipt_200 = data["paths"]["/api/invoices/{id}/receipt"]["get"]["responses"]["200"]
    assert "application/pdf" in receipt_200["content"]
    assert receipt_200["content"]["application/pdf"]["schema"]["format"] == "binary"
    assert "Content-Disposition" in receipt_200["headers"]


def test_upstream_auth_openapi_contract_integrity():
    for rel_path in (
        "contracts/auth_openapi.json",
        "services/MEGA-028-API-002/contracts/auth_openapi.json",
    ):
        path = Path(rel_path)
        assert path.exists(), f"Falta contrato upstream: {rel_path}"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == EXPECTED_AUTH_OPENAPI_SHA256
