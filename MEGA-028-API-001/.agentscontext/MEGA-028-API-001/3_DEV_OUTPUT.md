# Entrega de Desarrollo — MEGA-028-API-001 (Iteración de Remediación QA)

## Resumen Técnico
Se resolvieron los hallazgos de la auditoría QA (`4_QA_REPORT.json`) manteniendo intactos los contratos de código y la convención JWT obligatoria del proyecto:

1. **[CRITICAL] `contracts/auth_openapi.json` sincronizado con `app.openapi()` (`PO-4`, `AR-3`):**
   - Se ejecutó `export_auth_openapi()` desde `main.py` utilizando el entorno virtual del proyecto (`.venv/bin/python`), regenerando `contracts/auth_openapi.json` exactamente a partir de `app.openapi()` (OpenAPI `3.1.0`, título `MEGA-028 API - Backend Service API`, esquema `RefreshRequest`, códigos `200`, `401`, `403`, `422`, y `BearerAuth`).
2. **[WARNING] Entorno Python local para `pytest`:**
   - Se creó el entorno virtual local `.venv` (Python 3.12) con `fastapi`, `pydantic`, `email-validator`, `pyjwt`, `bcrypt==4.3.0`, `httpx` y `pytest`.
   - Se ejecutó `.venv/bin/pytest -v` con resultado **13 passed, 0 failed**.
3. **[MINOR] `JWT_SECRET_KEY` en `backend/auth/service.py`:**
   - Se mantiene `os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")` por cumplimiento explícito de la convención JWT obligatoria definida en la orden de trabajo multi-nodo (`HS256` + claim `sub`).

## Inventario de Archivos
- `backend/__init__.py`
- `backend/auth/__init__.py`
- `backend/auth/schemas.py`
- `backend/auth/service.py`
- `backend/auth/router.py`
- `main.py`
- `pytest.ini`
- `backend/tests/__init__.py`
- `backend/tests/test_auth.py`
- `tests/conftest.py`
- `tests/test_smoke.py`
- `contracts/auth_openapi.json` *(regenerado desde `export_auth_openapi()`)*
- `.agentscontext/MEGA-028-API-001/3_DEV_OUTPUT.md` *(actualizado)*
- `.agentscontext/MEGA-028-API-001/4_QA_TASK.md` *(actualizado)*

## Verificación Ejecutada
- `.venv/bin/python -c "from main import export_auth_openapi; p = export_auth_openapi(); print('Exported to:', p)"` -> `Exported to: contracts/auth_openapi.json`
- `.venv/bin/pytest -v` -> **`13 passed, 3 warnings in 3.37s`** (`exit_code: 0`)
  - `tests/test_smoke.py::test_app_boot_and_openapi_smoke` PASSED
  - `backend/tests/test_auth.py::test_login_and_get_me_cliente_happy_path` PASSED
  - `backend/tests/test_auth.py::test_login_soporte_and_access_support_only` PASSED
  - `backend/tests/test_auth.py::test_repository_uses_bcrypt_hashing` PASSED
  - `backend/tests/test_auth.py::test_login_invalid_credentials_returns_401` PASSED
  - `backend/tests/test_auth.py::test_login_unknown_user_returns_401` PASSED
  - `backend/tests/test_auth.py::test_me_without_token_returns_401` PASSED
  - `backend/tests/test_auth.py::test_me_with_invalid_token_returns_401` PASSED
  - `backend/tests/test_auth.py::test_me_with_refresh_token_returns_401` PASSED
  - `backend/tests/test_auth.py::test_refresh_token_happy_path_and_wrong_type_401` PASSED
  - `backend/tests/test_auth.py::test_support_only_forbidden_for_cliente_returns_403` PASSED
  - `backend/tests/test_auth.py::test_login_malformed_payload_returns_422` PASSED
  - `backend/tests/test_auth.py::test_openapi_contract_file_exists_and_matches_app` PASSED
