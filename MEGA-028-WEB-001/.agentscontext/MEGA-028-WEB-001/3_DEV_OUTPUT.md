# MEGA-028-WEB-001 - Resumen Técnico de Desarrollo

**Iniciativa:** `[MEGA-028-WEB-001]` Frontend Portal Base, Login, Facturas y Comprobantes
**Proyecto:** `MEGA-028-WEB` (`org1_frontend_react_vite`)
**Espacio de Trabajo:** `MEGA-028-WEB-001/`

## Contratos Upstream Verificados (Solo Lectura — BR-01 / BR-05)
- `services/MEGA-028-WEB-001/contracts/auth_openapi.json`: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85` (**INTACTO**)
- `services/MEGA-028-WEB-001/contracts/invoices_openapi.json`: `092e1fb71b802978cf53af8dad4f54e732c592641010dbf2459ad26e3f404ae0` (**INTACTO**)

## Archivos Creados en `frontend/`
- `frontend/package.json`
- `frontend/tsconfig.json`
- `frontend/vite.config.ts`
- `frontend/postcss.config.js`
- `frontend/tailwind.config.js`
- `frontend/index.html`
- `frontend/src/vite-env.d.ts`
- `frontend/src/index.css`
- `frontend/src/types/contracts.ts`
- `frontend/src/services/api.ts`
- `frontend/src/context/AuthContext.tsx`
- `frontend/src/components/ProtectedRoute.tsx`
- `frontend/src/components/PortalHeader.tsx`
- `frontend/src/components/ToastContainer.tsx`
- `frontend/src/components/InvoiceDetailModal.tsx`
- `frontend/src/pages/LoginPage.tsx`
- `frontend/src/pages/InvoicesPage.tsx`
- `frontend/src/App.tsx`
- `frontend/src/main.tsx`
- `frontend/src/test/setup.ts`
- `frontend/src/__tests__/portal.test.tsx`
- `.agentscontext/MEGA-028-WEB-001/4_QA_TASK.md`

## Cumplimiento de Reglas de Negocio
- **BR-01**: `api.ts` inyecta `Authorization: Bearer <token>` automáticamente en rutas protegidas y gestiona refresh single-flight ante `401`.
- **BR-02**: `ProtectedRoute` intercepta `/invoices` sin sesión válida y redirige a `/login` preservando `redirectedFrom`; `AuthContext` usa `sessionStorage` (`portal_auth_session`).
- **BR-03**: `InvoicesPage` permite filtrar simultáneamente por `start_date`, `end_date` y `status`, bloqueando llamadas si `start_date > end_date` (`filter-date-error`).
- **BR-04**: La descarga PDF deshabilita solo el botón de la fila correspondiente, muestra `invoice-download-spinner-{id}` y revierte con `toast-error` no bloqueante ante errores HTTP/red.
- **BR-05**: Cero componentes, rutas o endpoints de soporte; contratos OpenAPI y `tests/test_smoke.py` intactos.

## Conectividad Real con Backend
- `API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'`
- Proxy Vite `/api` -> `http://127.0.0.1:8000`
- Sin mocks, sin `setTimeout` simulados, sin dominios ficticios.
