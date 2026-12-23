# MEGA-028 — Portal de Autogestión de Clientes

Aplicación fullstack integrada que combina autenticación **JWT + RBAC**, consulta y descarga real de **comprobantes de facturas en PDF**, y gestión completa de **tickets de soporte**, junto con su suite de pruebas E2E, contratos OpenAPI canónicos y reporte de certificación QA.

---

## Arquitectura y Estructura del Repositorio

El repositorio consolida todos los módulos de la iniciativa **MEGA-028**:

| Carpeta | Descripción |
| --- | --- |
| `MEGA-028-API-001/` | Servicio de autenticación JWT, refresh de sesión, perfil `/api/auth/me` y control RBAC (`cliente` / `soporte`). |
| `MEGA-028-API-002/` | Servicio de facturación: listado paginado/filtrado, detalle con ítems y generación real de comprobante PDF (`%PDF-`). |
| `MEGA-028-API-003/` | Servicio de soporte: creación, listado filtrado, respuesta, cierre e inmutabilidad de tickets cerrados (`TICKET_CLOSED`). |
| `MEGA-028-WEB-001/` | Portal frontend React + Vite + TypeScript: Login, rutas protegidas, cabecera y vista de facturas con modal y descarga PDF. |
| `MEGA-028-WEB-002/` | Módulo frontend de soporte: creación de tickets, filtrado por estado, historial de respuestas y cierre. |
| `MEGA-028-INT-001/` | **Integrador E2E:** backend FastAPI federado (`services/backend/`), frontend React+Vite integrado (`services/frontend/`), contratos canónicos (`contracts/`), suite Pytest E2E (`tests/`) y reporte QA (`.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json`). |

> En la raíz del repositorio se conserva además el contenido previo de `main` (`app/`, `backend/`, `contracts/`, `services/`, `tests/`).

---

## Funcionalidades del Aplicativo

- **Autenticación y Seguridad (`auth_openapi.json`):**
  - `POST /api/auth/login` — Emite `access_token` (15 min) y `refresh_token` (7 días) con validación bcrypt.
  - `POST /api/auth/refresh` — Renueva el par de tokens.
  - `GET /api/auth/me` — Devuelve el perfil autenticado sin exponer contraseña ni hash.
  - `GET /api/auth/soporte/check` — Verificación RBAC exclusiva para el rol `soporte`.
  - `GET /api/auth/support-only` — Alias preservado por retrocompatibilidad.
- **Facturación (`invoices_openapi.json`):**
  - `GET /api/invoices` — Listado paginado y filtrado por `status`, `start_date` y `end_date` (valida rangos inválidos con `422`).
  - `GET /api/invoices/{id}` — Detalle de factura con aislamiento por titular (`403` ajena, `404` inexistente).
  - `GET /api/invoices/{id}/receipt` — Descarga real del comprobante en formato `application/pdf` (`factura_{id}.pdf`).
- **Panel de Soporte (`support_openapi.json`):**
  - `POST /api/support/tickets` — Creación de ticket (`201`, estado inicial `abierto`).
  - `GET /api/support/tickets` — Listado filtrado por estado.
  - `GET /api/support/tickets/{id}` — Detalle e historial de respuestas (`404` si no existe).
  - `PATCH /api/support/tickets/{id}` — Respuesta de `soporte`, cambio de estado y cierre (`403` para transiciones no permitidas por `cliente`, `400 TICKET_CLOSED` en tickets cerrados).

---

## Cómo Levantar el Proyecto Localmente

Ejecuta cada servicio en una terminal distinta:

### 1. Backend (FastAPI / Uvicorn)
```bash
cd MEGA-028-INT-001/services/backend
/tmp/mega028_e2e_venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```
*(Si no usas ese virtualenv, instala `fastapi`, `uvicorn`, `pydantic`, `email-validator`, `bcrypt` y `pyjwt` en tu entorno Python.)*

### 2. Frontend (React + Vite)
```bash
cd MEGA-028-INT-001/services/frontend
# En un clon limpio, instala dependencias primero:
# npm ci
VITE_API_BASE_URL=http://127.0.0.1:8001 VITE_API_URL=http://127.0.0.1:8001 npx vite --host 127.0.0.1 --port 5173 --strictPort
```

> **Nota importante sobre variables de entorno:** se pasan ambas variables porque `src/services/api.ts` lee `VITE_API_BASE_URL` (con fallback a `http://127.0.0.1:8000`) y `vite.config.ts` lee `VITE_API_URL` para el proxy `/api`. Si el puerto `8000` está ocupado por otro servicio (por ejemplo, Docker), omitir `VITE_API_BASE_URL` hará que el login envíe `{ email, password }` al backend equivocado y reciba `422 Field required: username`.

### URLs de Acceso
- **Portal Web:** http://127.0.0.1:5173/
- **API Backend:** http://127.0.0.1:8001
- **Swagger / OpenAPI Docs:** http://127.0.0.1:8001/docs

### Credenciales Seed
Definidas en `MEGA-028-INT-001/services/backend/backend/auth/service.py`:

| Rol | Email | Contraseña |
| --- | --- | --- |
| `cliente` | `cliente_test@example.com` | `Password123!` |
| `soporte` | `soporte_test@example.com` | `Soporte123!` |

---

## Contratos OpenAPI Canónicos (SHA-256 Verificados)

| Contrato | Versión | SHA-256 |
| --- | --- | --- |
| `contracts/auth_openapi.json` | `OPENAPI_3_1` v1.0.0 | `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85` |
| `contracts/invoices_openapi.json` | `OPENAPI_3_1` v1.0.0 | `092e1fb71b802978cf53af8dad4f54e732c592641010dbf2459ad26e3f404ae0` |
| `contracts/support_openapi.json` | `OPENAPI_3_1` v1.0.0 | `3cf75d90cbeacbd5681f848d90a2a438f83e9e8a1e9b3ec076f08cd2adb6d6fb` |

---

## Pruebas E2E y Certificación QA

### Ejecución de la Suite
```bash
cd MEGA-028-INT-001
E2E_BACKEND_PYTHON=/tmp/mega028_e2e_venv/bin/python /tmp/mega028_e2e_venv/bin/pytest -v \
  tests/test_e2e_contracts.py \
  tests/test_e2e_auth_invoices.py \
  tests/test_e2e_support_portal.py
```

### Resultado Certificado (`4_QA_REPORT.json`)
- **Veredicto:** `PASSED` (`quality_score: 92/100`)
- **Ejecución real:** `13 passed, 2 warnings in 13.35s` (`exit_code = 0`)
- **Cobertura verificada:**
  - `tests/test_e2e_contracts.py` (7/7): SHA-256 3/3, estructura OpenAPI + `BearerAuth`, conformidad live contra `GET /openapi.json`.
  - `tests/test_e2e_auth_invoices.py` (3/3): Login `200`/`401`, refresh, `/api/auth/me`, RBAC `/api/auth/soporte/check`, facturas filtradas + `422`, detalle `200`/`403`/`404` y PDF válido (`%PDF-`).
  - `tests/test_e2e_support_portal.py` (3/3): Ciclo de vida completo de tickets (`201`, filtrado, `403`, respuesta `soporte`, cierre `cliente`, `400 TICKET_CLOSED`), HTML real servido por Vite (`id="root"`, `/src/main.tsx`) y trazabilidad `31/31` de `data-testid`.

---

## Resumen de Trabajo Realizado

1. **Auditoría QA y Validación Live (`MEGA-028-INT-001`):**
   - Verificación de las remediaciones del backend federado (`router.include_router(auth_router)` en `mega_028_api_001.py`, exception handlers registrados en `app/main.py`, y exposición de `GET /api/auth/soporte/check` con `RoleCheckResponse`).
   - Verificación de alineación del frontend React+Vite y sincronización de `services/frontend/src` con `services/frontend/frontend/src`.
   - Ejecución live de la suite E2E (13/13 `PASSED`), revisión de logs y generación de `MEGA-028-INT-001/.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json`.
   - Documentación de observaciones menores (symlink local `node_modules`, warning `health_check_health_get` duplicado, doble `index.html` escaneado por Vite y endpoint heredado `/api/auth/support-only`).
2. **Diagnóstico del Login Local:**
   - Identificación del desajuste `VITE_API_BASE_URL` vs `VITE_API_URL` en `services/frontend/src/services/api.ts`, que provocaba colisión contra el puerto `8000` (donde otro servicio esperaba `username` en lugar de `email`).
3. **Publicación en GitHub:**
   - Configuración de `.gitignore` unificado (excluyendo `node_modules` tanto directorio como symlink, `ma_config.json`, `__pycache__`, `.pytest_cache`, `*.log`, `.env` y `.DS_Store`).
   - Subida inicial de `MEGA-028-INT-001` en `feat/MEGA-028-INT-001`.
   - Subida del workspace completo (las 6 carpetas `MEGA-028-*`, 529 archivos) en `feat/MEGA-028-ALL`.
   - Merge limpio a `main` (`b5f4fc2`) preservando el historial existente del repositorio.
