# MEGA-028-INT-001 — Entrega de Desarrollo / Remediación QA (`3_DEV_OUTPUT.md`)

**Iniciativa:** `[MEGA-028-INT-001]` Integrador E2E y Certificación del Portal Web
**Proyecto:** `MEGA-028-INT`
**Perfil:** `org1_e2e_integrator`

## 1. Remediaciones Aplicadas
1. **`services/backend/app/routers/mega_028_api_001.py`**:
   - Reemplazado `app.include_router(auth_router)` por `router.include_router(auth_router)` para que el router federado exponga `/api/auth/*`.
   - Eliminados los decoradores inválidos `@router.exception_handler(AuthHTTPException)` y `@router.exception_handler(RequestValidationError)`.
2. **`services/backend/app/main.py`**:
   - Registrados `@app.exception_handler(AuthHTTPException)` y `@app.exception_handler(RequestValidationError)` sobre la instancia principal `FastAPI`.
3. **`services/backend/backend/auth/schemas.py` y `services/backend/backend/auth/router.py`**:
   - Agregado `RoleCheckResponse` (`authorized`, `email`, `role`, `message`).
   - Expuesto `GET /api/auth/soporte/check` cumpliendo exactamente con `contracts/auth_openapi.json`.
   - Se preservó `GET /api/auth/support-only` por compatibilidad.
4. **`services/frontend/`**:
   - Alineada la estructura React+Vite en la raíz de `services/frontend/` (`src/`, `package.json`, `package-lock.json`, `postcss.config.js`, `tailwind.config.js`, `tsconfig.json`, `vite.config.ts`, `index.html`) con symlink a `node_modules` de `MEGA-028-WEB-002/frontend/node_modules`, permitiendo que `tests/conftest.py` detecte `runtime = "vite"` en lugar del placeholder `static`.
   - Configurado `proxy['/api'].target` en `services/frontend/vite.config.ts` para usar `process.env.VITE_API_URL || process.env.BACKEND_API_URL || 'http://127.0.0.1:8000'`.
5. **`tests/test_e2e_support_portal.py`**:
   - Reforzado `test_frontend_server_responds_html` para rechazar el placeholder `"Application Ready"` y exigir `id="root"` y `/src/main.tsx` (o `/assets/`).
6. **`e2e/README.md`**:
   - Creado para documentar la equivalencia de los artefactos referenciados con `tests/test_e2e_*.py` y el comando exacto de ejecución.

## 2. Integridad de Contratos y Reglas Respetadas
- `contracts/auth_openapi.json`, `contracts/invoices_openapi.json` y `contracts/support_openapi.json` intactos (SHA-256 3/3 OK).
- `tests/conftest.py` intacto (sin puertos hardcodeados).

## 3. Verificación E2E Live Ejecutada
- Entorno virtual temporal: `/tmp/mega028_e2e_venv` (Python 3.12.16 con `pytest`, `fastapi`, `uvicorn`, `pydantic`, `email-validator`, `bcrypt==4.3.0`, `pyjwt`, `httpx`).
- `py_compile` sobre `tests/test_e2e_*.py` y archivos Python modificados en `services/backend/`: **OK**.
- Suite E2E ejecutada: `E2E_BACKEND_PYTHON=/tmp/mega028_e2e_venv/bin/python /tmp/mega028_e2e_venv/bin/pytest -v tests/test_e2e_contracts.py tests/test_e2e_auth_invoices.py tests/test_e2e_support_portal.py` → **13/13 PASSED**.
- Nota: `tests/test_smoke.py` (preexistente) requiere Playwright (`page`, `sandbox_url`), fuera del alcance de este entorno sin fixtures Playwright.
