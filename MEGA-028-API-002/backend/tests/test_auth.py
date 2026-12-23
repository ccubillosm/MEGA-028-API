import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.auth.service import UserRepository, verify_password
from main import app, export_auth_openapi

client = TestClient(app)


def _login(email: str, password: str):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_login_and_get_me_cliente_happy_path():
    resp = _login("cliente_test@example.com", "Password123!")
    assert resp.status_code == 200
    tokens = resp.json()
    assert tokens["token_type"] == "bearer"
    assert tokens["expires_in"] == 900
    assert isinstance(tokens["access_token"], str) and len(tokens["access_token"]) > 0
    assert isinstance(tokens["refresh_token"], str) and len(tokens["refresh_token"]) > 0

    me_resp = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me_resp.status_code == 200
    profile = me_resp.json()
    assert profile["email"] == "cliente_test@example.com"
    assert profile["role"] == "cliente"
    assert "password" not in profile
    assert "hashed_password" not in profile


def test_login_soporte_and_access_support_only():
    resp = _login("soporte_test@example.com", "Soporte123!")
    assert resp.status_code == 200
    access_token = resp.json()["access_token"]

    support_resp = client.get(
        "/api/auth/support-only",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert support_resp.status_code == 200
    body = support_resp.json()
    assert body["status"] == "ok"
    assert body["role"] == "soporte"


def test_repository_uses_bcrypt_hashing():
    repo = UserRepository()
    user = repo.get_by_email("cliente_test@example.com")
    assert user is not None
    assert user.hashed_password != "Password123!"
    assert user.hashed_password.startswith("$2")
    assert verify_password("Password123!", user.hashed_password) is True
    assert verify_password("WrongPass!", user.hashed_password) is False


def test_login_invalid_credentials_returns_401():
    resp = _login("cliente_test@example.com", "PasswordErronea!")
    assert resp.status_code == 401
    body = resp.json()
    assert body["detail"] == "Credenciales inválidas"
    assert body["code"] == "INVALID_CREDENTIALS"
    assert body["status_code"] == 401


def test_login_unknown_user_returns_401():
    resp = _login("noexiste@example.com", "Password123!")
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Credenciales inválidas"


def test_me_without_token_returns_401():
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401
    assert resp.json()["code"] == "INVALID_TOKEN"


def test_me_with_invalid_token_returns_401():
    resp = client.get(
        "/api/auth/me", headers={"Authorization": "Bearer token.invalido.jwt"}
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == "INVALID_TOKEN"


def test_me_with_refresh_token_returns_401():
    tokens = _login("cliente_test@example.com", "Password123!").json()
    resp = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {tokens['refresh_token']}"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == "INVALID_TOKEN_TYPE"


def test_refresh_token_happy_path_and_wrong_type_401():
    tokens = _login("cliente_test@example.com", "Password123!").json()
    refresh_resp = client.post(
        "/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert refresh_resp.status_code == 200
    new_tokens = refresh_resp.json()
    assert new_tokens["token_type"] == "bearer"
    assert "access_token" in new_tokens and "refresh_token" in new_tokens

    bad_resp = client.post(
        "/api/auth/refresh", json={"refresh_token": tokens["access_token"]}
    )
    assert bad_resp.status_code == 401
    assert bad_resp.json()["code"] == "INVALID_TOKEN_TYPE"


def test_support_only_forbidden_for_cliente_returns_403():
    tokens = _login("cliente_test@example.com", "Password123!").json()
    resp = client.get(
        "/api/auth/support-only",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert resp.status_code == 403
    body = resp.json()
    assert body["detail"] == "No cuenta con los permisos necesarios para realizar la acción"
    assert body["code"] == "FORBIDDEN_ROLE"
    assert body["status_code"] == 403


def test_login_malformed_payload_returns_422():
    resp = client.post("/api/auth/login", json={"email": "not-an-email"})
    assert resp.status_code == 422
    body = resp.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["status_code"] == 422


def test_openapi_contract_file_exists_and_matches_app():
    contract_path = Path("contracts/auth_openapi.json")
    assert contract_path.exists()
    data = json.loads(contract_path.read_text(encoding="utf-8"))
    assert data["openapi"].startswith("3.")
    assert "BearerAuth" in data["components"]["securitySchemes"]
    for path in (
        "/api/auth/login",
        "/api/auth/refresh",
        "/api/auth/me",
        "/api/auth/support-only",
    ):
        assert path in data["paths"]
    for schema_name in ("TokenResponse", "UserProfile", "ErrorResponse"):
        assert schema_name in data["components"]["schemas"]
    assert set(data["paths"]["/api/auth/login"]["post"]["responses"].keys()) >= {
        "200",
        "401",
        "422",
    }
    assert set(data["paths"]["/api/auth/support-only"]["get"]["responses"].keys()) >= {
        "200",
        "401",
        "403",
    }
    assert data == app.openapi()
