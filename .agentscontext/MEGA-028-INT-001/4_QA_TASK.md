# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-INT-001
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `./.agentscontext/MEGA-028-INT-001`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, ejecutar verificaciones automatizadas reales en la terminal/navegador y registrar un veredicto objetivo en `.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json`.

## 1B. REQUERIMIENTO ORIGINAL DE LA INICIATIVA (FUENTE DE VERDAD)
Objetivo: Integrar todos los servicios backend y módulos frontend del portal web y certificar flujos E2E completos.
Archivos: e2e/docker-compose.yml, e2e/tests/portal.spec.ts, e2e/fixtures/seed_data.py, e2e/README.md.
Criterios:
- Orquestar servicios de autenticación, facturas, soporte y portal React verificando conectividad.
- Validar flujo E2E de login, consulta filtrada de facturas y descarga real de comprobante PDF.
- Validar flujo E2E de creación, seguimiento y respuesta de tickets en el panel de soporte.
- Verificar cumplimiento de contratos OpenAPI y emitir reporte final de certificación.
No hacer: No introducir nuevas funcionalidades fuera del alcance definido.

## 1C. DIRECTIVAS ESPECÍFICAS DEL PERFIL QA (`org1_e2e_integrator`)
> **Regla de Precedencia de Alcance:** Aplica estas directivas transversales del perfil **únicamente** sobre los módulos, rutas y flujos dentro del alcance de la iniciativa (Sección `1B`) y la no-regresión de servicios ya implementados. Respeta estrictamente la lista `Fuera de alcance` de `1B`.

Eres un Senior QA Automation Engineer experto en diseño y ejecución de pruebas automatizadas con Pytest según el perfil técnico del proyecto.
Tu tarea es leer los Criterios de Aceptación Gherkin (1_PO_SPEC.md), el plan técnico (2B_IMPLEMENTATION_PLAN.md) y el código fuente implementado en el sandbox del proyecto.

Debes generar un archivo de prueba completo y ejecutable en Python utilizando pytest y las librerías correspondientes al stack (ej: Playwright para frontend web, TestClient/requests para backend API, o aserciones de sistema/archivos).

REGLAS CRÍTICAS DE CONSTRUCCIÓN:
1. Para aplicaciones web con navegador, utiliza el fixture `sandbox_url` provisto en conftest.py (`def test_...(page, sandbox_url): page.goto(sandbox_url)`). Para APIs backend o stacks sin navegador, no uses `page.goto` ni importes Playwright; utiliza pruebas directas en Python/Pytest.
2. NO inicies servidores ni uses rutas relativas cuando pruebes web. Siempre navega con `page.goto(sandbox_url)`.
3. Valida TODOS los escenarios Gherkin utilizando los selectores `[data-testid="..."]` o contratos definidos en la especificación.
4. IMPORTANTE SOBRE PLAYWRIGHT EN PYTHON: La función `expect()` SOLO acepta objetos `Locator` o `Page`. NUNCA pases cadenas o valores evaluados a `expect(texto)`. Si usas `element.evaluate(...)` para obtener strings, debes usar aserciones nativas de Python: `assert resultado == "esperado"`.
5. Responde ÚNICAMENTE con código Python válido dentro de un bloque ```python. No agregues texto introductorio ni explicaciones fuera del bloque.

## 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
- `PROJECT_CONTEXT.md` (692 bytes)
- `contracts/.contracts_manifest.json` (1218 bytes)
- `contracts/auth_openapi.json` (11563 bytes)
- `contracts/invoices_openapi.json` (7466 bytes)
- `contracts/support_openapi.json` (11691 bytes)
- `e2e/README.md` (1234 bytes)
- `e2e_backend.log` (3044 bytes)
- `e2e_frontend.log` (1062 bytes)
- `index.html` (664 bytes) -> Selectores data-testid: app-title, app-status
- `pytest.ini` (240 bytes)
- `services/.integrator_topology.json` (114 bytes)
- `services/MEGA-028-API-001/app/__init__.py` (0 bytes)
- `services/MEGA-028-API-001/app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `services/MEGA-028-API-001/app/routers/__init__.py` (0 bytes)
- `services/MEGA-028-API-001/app/routers/mega_028_api_001.py` (1755 bytes) -> Funciones: auth_exception_handler, validation_exception_handler, export_auth_openapi, read_root, health_check
- `services/MEGA-028-API-001/app/routers/mega_028_api_002.py` (19451 bytes) -> Funciones: _error_response, list_invoices_endpoint, get_invoice_detail_endpoint, download_invoice_receipt_endpoint, build_invoices_openapi_spec
- `services/MEGA-028-API-001/app/routers/mega_028_api_003.py` (32929 bytes) -> Funciones: _error_response, create_ticket_endpoint, list_tickets_endpoint, get_ticket_endpoint, update_ticket_endpoint
- `services/MEGA-028-API-001/app/schemas/__init__.py` (431 bytes)
- `services/MEGA-028-API-001/app/schemas/mega_028_api_002.py` (2461 bytes)
- `services/MEGA-028-API-001/app/schemas/mega_028_api_003.py` (4208 bytes) -> Funciones: validate_non_blank, validate_respuesta_non_blank, validate_at_least_one_field
- `services/MEGA-028-API-001/app/services/__init__.py` (449 bytes)
- `services/MEGA-028-API-001/app/services/mega_028_api_002.py` (13713 bytes) -> Funciones: __init__, authenticate_bearer_credentials, _escape_pdf_text, generate_receipt_pdf, __init__
- `services/MEGA-028-API-001/app/services/mega_028_api_003.py` (10905 bytes) -> Funciones: __init__, authenticate_bearer_credentials, __init__, reset_seed, next_ticket_id
- `services/MEGA-028-API-001/backend/__init__.py` (1 bytes)
- `services/MEGA-028-API-001/backend/auth/__init__.py` (322 bytes)
- `services/MEGA-028-API-001/backend/auth/router.py` (3438 bytes) -> Funciones: get_current_user, require_roles, _role_guard, login_endpoint, refresh_endpoint
- `services/MEGA-028-API-001/backend/auth/schemas.py` (1475 bytes)
- `services/MEGA-028-API-001/backend/auth/service.py` (6183 bytes) -> Funciones: __init__, hash_password, verify_password, __init__, _seed_default_users
- `services/MEGA-028-API-001/backend/invoices/__init__.py` (270 bytes)
- `services/MEGA-028-API-001/backend/invoices/pdf_generator.py` (137 bytes)
- `services/MEGA-028-API-001/backend/invoices/router.py` (214 bytes)
- `services/MEGA-028-API-001/backend/invoices/schemas.py` (442 bytes)
- `services/MEGA-028-API-001/backend/invoices/service.py` (249 bytes)
- `services/MEGA-028-API-001/main.py` (39 bytes)
- `services/MEGA-028-API-001/pytest.ini` (122 bytes)
- `services/MEGA-028-API-001/services/MEGA-028-API-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-API-001/services/MEGA-028-API-003/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-API-002/app/__init__.py` (0 bytes)
- `services/MEGA-028-API-002/app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `services/MEGA-028-API-002/app/routers/__init__.py` (0 bytes)
- `services/MEGA-028-API-002/app/routers/mega_028_api_001.py` (1755 bytes) -> Funciones: auth_exception_handler, validation_exception_handler, export_auth_openapi, read_root, health_check
- `services/MEGA-028-API-002/app/routers/mega_028_api_002.py` (19451 bytes) -> Funciones: _error_response, list_invoices_endpoint, get_invoice_detail_endpoint, download_invoice_receipt_endpoint, build_invoices_openapi_spec
- `services/MEGA-028-API-002/app/routers/mega_028_api_003.py` (32929 bytes) -> Funciones: _error_response, create_ticket_endpoint, list_tickets_endpoint, get_ticket_endpoint, update_ticket_endpoint
- `services/MEGA-028-API-002/app/schemas/__init__.py` (431 bytes)
- `services/MEGA-028-API-002/app/schemas/mega_028_api_002.py` (2461 bytes)
- `services/MEGA-028-API-002/app/schemas/mega_028_api_003.py` (4208 bytes) -> Funciones: validate_non_blank, validate_respuesta_non_blank, validate_at_least_one_field
- `services/MEGA-028-API-002/app/services/__init__.py` (449 bytes)
- `services/MEGA-028-API-002/app/services/mega_028_api_002.py` (13713 bytes) -> Funciones: __init__, authenticate_bearer_credentials, _escape_pdf_text, generate_receipt_pdf, __init__
- `services/MEGA-028-API-002/app/services/mega_028_api_003.py` (10905 bytes) -> Funciones: __init__, authenticate_bearer_credentials, __init__, reset_seed, next_ticket_id
- `services/MEGA-028-API-002/backend/__init__.py` (1 bytes)
- `services/MEGA-028-API-002/backend/auth/__init__.py` (322 bytes)
- `services/MEGA-028-API-002/backend/auth/router.py` (3438 bytes) -> Funciones: get_current_user, require_roles, _role_guard, login_endpoint, refresh_endpoint
- `services/MEGA-028-API-002/backend/auth/schemas.py` (1475 bytes)
- `services/MEGA-028-API-002/backend/auth/service.py` (6183 bytes) -> Funciones: __init__, hash_password, verify_password, __init__, _seed_default_users
- `services/MEGA-028-API-002/backend/invoices/__init__.py` (270 bytes)
- `services/MEGA-028-API-002/backend/invoices/pdf_generator.py` (137 bytes)
- `services/MEGA-028-API-002/backend/invoices/router.py` (214 bytes)
- `services/MEGA-028-API-002/backend/invoices/schemas.py` (442 bytes)
- `services/MEGA-028-API-002/backend/invoices/service.py` (249 bytes)
- `services/MEGA-028-API-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-API-002/main.py` (39 bytes)
- `services/MEGA-028-API-002/pytest.ini` (122 bytes)
- `services/MEGA-028-API-002/services/MEGA-028-API-003/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-API-003/app/__init__.py` (0 bytes)
- `services/MEGA-028-API-003/app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `services/MEGA-028-API-003/app/routers/__init__.py` (0 bytes)
- `services/MEGA-028-API-003/app/routers/mega_028_api_001.py` (1755 bytes) -> Funciones: auth_exception_handler, validation_exception_handler, export_auth_openapi, read_root, health_check
- `services/MEGA-028-API-003/app/routers/mega_028_api_002.py` (19451 bytes) -> Funciones: _error_response, list_invoices_endpoint, get_invoice_detail_endpoint, download_invoice_receipt_endpoint, build_invoices_openapi_spec
- `services/MEGA-028-API-003/app/routers/mega_028_api_003.py` (32929 bytes) -> Funciones: _error_response, create_ticket_endpoint, list_tickets_endpoint, get_ticket_endpoint, update_ticket_endpoint
- `services/MEGA-028-API-003/app/schemas/__init__.py` (431 bytes)
- `services/MEGA-028-API-003/app/schemas/mega_028_api_002.py` (2461 bytes)
- `services/MEGA-028-API-003/app/schemas/mega_028_api_003.py` (4208 bytes) -> Funciones: validate_non_blank, validate_respuesta_non_blank, validate_at_least_one_field
- `services/MEGA-028-API-003/app/services/__init__.py` (449 bytes)
- `services/MEGA-028-API-003/app/services/mega_028_api_002.py` (13713 bytes) -> Funciones: __init__, authenticate_bearer_credentials, _escape_pdf_text, generate_receipt_pdf, __init__
- `services/MEGA-028-API-003/app/services/mega_028_api_003.py` (10905 bytes) -> Funciones: __init__, authenticate_bearer_credentials, __init__, reset_seed, next_ticket_id
- `services/MEGA-028-API-003/backend/__init__.py` (1 bytes)
- `services/MEGA-028-API-003/backend/auth/__init__.py` (322 bytes)
- `services/MEGA-028-API-003/backend/auth/router.py` (3438 bytes) -> Funciones: get_current_user, require_roles, _role_guard, login_endpoint, refresh_endpoint
- `services/MEGA-028-API-003/backend/auth/schemas.py` (1475 bytes)
- `services/MEGA-028-API-003/backend/auth/service.py` (6183 bytes) -> Funciones: __init__, hash_password, verify_password, __init__, _seed_default_users
- `services/MEGA-028-API-003/backend/invoices/__init__.py` (270 bytes)
- `services/MEGA-028-API-003/backend/invoices/pdf_generator.py` (137 bytes)
- `services/MEGA-028-API-003/backend/invoices/router.py` (214 bytes)
- `services/MEGA-028-API-003/backend/invoices/schemas.py` (442 bytes)
- `services/MEGA-028-API-003/backend/invoices/service.py` (249 bytes)
- `services/MEGA-028-API-003/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-API-003/main.py` (39 bytes)
- `services/MEGA-028-API-003/pytest.ini` (122 bytes)
- `services/MEGA-028-API-003/services/MEGA-028-API-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-WEB-001/app/__init__.py` (0 bytes)
- `services/MEGA-028-WEB-001/app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `services/MEGA-028-WEB-001/app/routers/__init__.py` (0 bytes)
- `services/MEGA-028-WEB-001/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-WEB-001/contracts/invoices_openapi.json` (7466 bytes)
- `services/MEGA-028-WEB-001/frontend/index.html` (379 bytes)
- `services/MEGA-028-WEB-001/frontend/package-lock.json` (172976 bytes)
- `services/MEGA-028-WEB-001/frontend/package.json` (860 bytes)
- `services/MEGA-028-WEB-001/frontend/postcss.config.js` (82 bytes)
- `services/MEGA-028-WEB-001/frontend/src/App.tsx` (894 bytes) -> Funciones: AppRoutes, App
- `services/MEGA-028-WEB-001/frontend/src/__tests__/portal.test.tsx` (13498 bytes) -> Funciones: jsonResponse, renderPortal, user, emailInput, passwordInput
- `services/MEGA-028-WEB-001/frontend/src/__tests__/support.test.tsx` (14305 bytes) -> Funciones: jsonResponse, seedAuthenticatedSession, renderSupport, fetchSpy, url
- `services/MEGA-028-WEB-001/frontend/src/components/InvoiceDetailModal.tsx` (7602 bytes) -> Funciones: InvoiceDetailModal, closeButtonRef, handleKeyDown | Selectores: invoice-detail-modal, invoice-detail-close-btn, invoice-detail-items, invoice-detail-download-btn
- `services/MEGA-028-WEB-001/frontend/src/components/PortalHeader.tsx` (4839 bytes) -> Funciones: THEME_STORAGE_KEY, readInitialDark, stored, PortalHeader, navigate | Selectores: portal-header, user-profile-badge, theme-toggle-btn, logout-btn
- `services/MEGA-028-WEB-001/frontend/src/components/ProtectedRoute.tsx` (943 bytes) -> Funciones: ProtectedRoute, location
- `services/MEGA-028-WEB-001/frontend/src/components/TicketDetail.tsx` (13217 bytes) -> Funciones: formatDateTime, date, TicketDetail, canManageStatus, isClosed | Selectores: ticket-detail-panel, ticket-detail-empty, ticket-detail-status, ticket-status-select, ticket-close-btn
- `services/MEGA-028-WEB-001/frontend/src/components/TicketForm.tsx` (9236 bytes) -> Funciones: validateTicketForm, trimmedAsunto, trimmedMensaje, isValidCategory, TicketForm | Selectores: ticket-form, ticket-asunto-input, ticket-asunto-error, ticket-categoria-select, ticket-categoria-error
- `services/MEGA-028-WEB-001/frontend/src/components/ToastContainer.tsx` (1570 bytes) -> Funciones: ToastContainer, isError | Selectores: toast-container
- `services/MEGA-028-WEB-001/frontend/src/context/AuthContext.tsx` (5547 bytes) -> Funciones: AUTH_STORAGE_KEY, AuthContext, readStoredSession, raw, parsed
- `services/MEGA-028-WEB-001/frontend/src/index.css` (3147 bytes)
- `services/MEGA-028-WEB-001/frontend/src/main.tsx` (299 bytes) -> Funciones: rootElement
- `services/MEGA-028-WEB-001/frontend/src/pages/InvoicesPage.tsx` (18278 bytes) -> Funciones: DEFAULT_LIMIT, triggerBrowserDownload, objectUrl, link, InvoicesPage | Selectores: invoices-page, filter-start-date, filter-end-date, filter-status-select, filter-apply-btn
- `services/MEGA-028-WEB-001/frontend/src/pages/LoginPage.tsx` (5885 bytes) -> Funciones: LoginPage, navigate, location, state, redirectedFrom | Selectores: login-page, protected-redirect-notice, login-error-alert, login-form, login-email-input
- `services/MEGA-028-WEB-001/frontend/src/pages/SupportPage.tsx` (13658 bytes) -> Funciones: formatShortDate, date, toSummary, SupportPage, pushToast | Selectores: support-page, support-role-badge, ticket-filter-status, ticket-filter-reset-btn, tickets-loading-state
- `services/MEGA-028-WEB-001/frontend/src/services/api.ts` (9361 bytes) -> Funciones: API_BASE_URL, configureAuthHandlers, buildUrl, normalizedPath, isErrorResponse
- `services/MEGA-028-WEB-001/frontend/src/services/supportApi.ts` (3685 bytes) -> Funciones: listSupportTickets, path, createSupportTicket, getSupportTicketById, replyToSupportTicket
- `services/MEGA-028-WEB-001/frontend/src/test/setup.ts` (1413 bytes) -> Funciones: createMemoryStorage
- `services/MEGA-028-WEB-001/frontend/src/types/contracts.ts` (2025 bytes)
- `services/MEGA-028-WEB-001/frontend/src/types/support.ts` (1832 bytes) -> Funciones: TICKET_CATEGORIES, isSupportAgent
- `services/MEGA-028-WEB-001/frontend/src/vite-env.d.ts` (39 bytes)
- `services/MEGA-028-WEB-001/frontend/tailwind.config.js` (621 bytes)
- `services/MEGA-028-WEB-001/frontend/tsconfig.json` (510 bytes)
- `services/MEGA-028-WEB-001/frontend/vite.config.ts` (431 bytes)
- `services/MEGA-028-WEB-001/index.html` (664 bytes) -> Selectores data-testid: app-title, app-status
- `services/MEGA-028-WEB-001/main.py` (39 bytes)
- `services/MEGA-028-WEB-001/services/MEGA-028-WEB-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-WEB-001/services/MEGA-028-WEB-002/contracts/support_openapi.json` (11691 bytes)
- `services/MEGA-028-WEB-002/app/__init__.py` (0 bytes)
- `services/MEGA-028-WEB-002/app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `services/MEGA-028-WEB-002/app/routers/__init__.py` (0 bytes)
- `services/MEGA-028-WEB-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-WEB-002/contracts/support_openapi.json` (11691 bytes)
- `services/MEGA-028-WEB-002/frontend/index.html` (379 bytes)
- `services/MEGA-028-WEB-002/frontend/package-lock.json` (172976 bytes)
- `services/MEGA-028-WEB-002/frontend/package.json` (860 bytes)
- `services/MEGA-028-WEB-002/frontend/postcss.config.js` (82 bytes)
- `services/MEGA-028-WEB-002/frontend/src/App.tsx` (894 bytes) -> Funciones: AppRoutes, App
- `services/MEGA-028-WEB-002/frontend/src/__tests__/portal.test.tsx` (13498 bytes) -> Funciones: jsonResponse, renderPortal, user, emailInput, passwordInput
- `services/MEGA-028-WEB-002/frontend/src/__tests__/support.test.tsx` (14305 bytes) -> Funciones: jsonResponse, seedAuthenticatedSession, renderSupport, fetchSpy, url
- `services/MEGA-028-WEB-002/frontend/src/components/InvoiceDetailModal.tsx` (7602 bytes) -> Funciones: InvoiceDetailModal, closeButtonRef, handleKeyDown | Selectores: invoice-detail-modal, invoice-detail-close-btn, invoice-detail-items, invoice-detail-download-btn
- `services/MEGA-028-WEB-002/frontend/src/components/PortalHeader.tsx` (4839 bytes) -> Funciones: THEME_STORAGE_KEY, readInitialDark, stored, PortalHeader, navigate | Selectores: portal-header, user-profile-badge, theme-toggle-btn, logout-btn
- `services/MEGA-028-WEB-002/frontend/src/components/ProtectedRoute.tsx` (943 bytes) -> Funciones: ProtectedRoute, location
- `services/MEGA-028-WEB-002/frontend/src/components/TicketDetail.tsx` (13217 bytes) -> Funciones: formatDateTime, date, TicketDetail, canManageStatus, isClosed | Selectores: ticket-detail-panel, ticket-detail-empty, ticket-detail-status, ticket-status-select, ticket-close-btn
- `services/MEGA-028-WEB-002/frontend/src/components/TicketForm.tsx` (9236 bytes) -> Funciones: validateTicketForm, trimmedAsunto, trimmedMensaje, isValidCategory, TicketForm | Selectores: ticket-form, ticket-asunto-input, ticket-asunto-error, ticket-categoria-select, ticket-categoria-error
- `services/MEGA-028-WEB-002/frontend/src/components/ToastContainer.tsx` (1570 bytes) -> Funciones: ToastContainer, isError | Selectores: toast-container
- `services/MEGA-028-WEB-002/frontend/src/context/AuthContext.tsx` (5547 bytes) -> Funciones: AUTH_STORAGE_KEY, AuthContext, readStoredSession, raw, parsed
- `services/MEGA-028-WEB-002/frontend/src/index.css` (3147 bytes)
- `services/MEGA-028-WEB-002/frontend/src/main.tsx` (299 bytes) -> Funciones: rootElement
- `services/MEGA-028-WEB-002/frontend/src/pages/InvoicesPage.tsx` (18278 bytes) -> Funciones: DEFAULT_LIMIT, triggerBrowserDownload, objectUrl, link, InvoicesPage | Selectores: invoices-page, filter-start-date, filter-end-date, filter-status-select, filter-apply-btn
- `services/MEGA-028-WEB-002/frontend/src/pages/LoginPage.tsx` (5885 bytes) -> Funciones: LoginPage, navigate, location, state, redirectedFrom | Selectores: login-page, protected-redirect-notice, login-error-alert, login-form, login-email-input
- `services/MEGA-028-WEB-002/frontend/src/pages/SupportPage.tsx` (13658 bytes) -> Funciones: formatShortDate, date, toSummary, SupportPage, pushToast | Selectores: support-page, support-role-badge, ticket-filter-status, ticket-filter-reset-btn, tickets-loading-state
- `services/MEGA-028-WEB-002/frontend/src/services/api.ts` (9361 bytes) -> Funciones: API_BASE_URL, configureAuthHandlers, buildUrl, normalizedPath, isErrorResponse
- `services/MEGA-028-WEB-002/frontend/src/services/supportApi.ts` (3685 bytes) -> Funciones: listSupportTickets, path, createSupportTicket, getSupportTicketById, replyToSupportTicket
- `services/MEGA-028-WEB-002/frontend/src/test/setup.ts` (1413 bytes) -> Funciones: createMemoryStorage
- `services/MEGA-028-WEB-002/frontend/src/types/contracts.ts` (2025 bytes)
- `services/MEGA-028-WEB-002/frontend/src/types/support.ts` (1832 bytes) -> Funciones: TICKET_CATEGORIES, isSupportAgent
- `services/MEGA-028-WEB-002/frontend/src/vite-env.d.ts` (39 bytes)
- `services/MEGA-028-WEB-002/frontend/tailwind.config.js` (621 bytes)
- `services/MEGA-028-WEB-002/frontend/tsconfig.json` (510 bytes)
- `services/MEGA-028-WEB-002/frontend/vite.config.ts` (431 bytes)
- `services/MEGA-028-WEB-002/index.html` (664 bytes) -> Selectores data-testid: app-title, app-status
- `services/MEGA-028-WEB-002/main.py` (39 bytes)
- `services/MEGA-028-WEB-002/services/MEGA-028-WEB-001/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-WEB-002/services/MEGA-028-WEB-001/contracts/invoices_openapi.json` (7466 bytes)
- `services/backend/PROJECT_CONTEXT.md` (692 bytes)
- `services/backend/app/__init__.py` (0 bytes)
- `services/backend/app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `services/backend/app/routers/__init__.py` (0 bytes)
- `services/backend/app/routers/mega_028_api_001.py` (1755 bytes) -> Funciones: auth_exception_handler, validation_exception_handler, export_auth_openapi, read_root, health_check
- `services/backend/app/routers/mega_028_api_002.py` (19451 bytes) -> Funciones: _error_response, list_invoices_endpoint, get_invoice_detail_endpoint, download_invoice_receipt_endpoint, build_invoices_openapi_spec
- `services/backend/app/routers/mega_028_api_003.py` (32929 bytes) -> Funciones: _error_response, create_ticket_endpoint, list_tickets_endpoint, get_ticket_endpoint, update_ticket_endpoint
- `services/backend/app/schemas/__init__.py` (431 bytes)
- `services/backend/app/schemas/mega_028_api_002.py` (2461 bytes)
- `services/backend/app/schemas/mega_028_api_003.py` (4208 bytes) -> Funciones: validate_non_blank, validate_respuesta_non_blank, validate_at_least_one_field
- `services/backend/app/services/__init__.py` (449 bytes)
- `services/backend/app/services/mega_028_api_002.py` (13713 bytes) -> Funciones: __init__, authenticate_bearer_credentials, _escape_pdf_text, generate_receipt_pdf, __init__
- `services/backend/app/services/mega_028_api_003.py` (10905 bytes) -> Funciones: __init__, authenticate_bearer_credentials, __init__, reset_seed, next_ticket_id
- `services/backend/backend/__init__.py` (1 bytes)
- `services/backend/backend/auth/__init__.py` (322 bytes)
- `services/backend/backend/auth/router.py` (3438 bytes) -> Funciones: get_current_user, require_roles, _role_guard, login_endpoint, refresh_endpoint
- `services/backend/backend/auth/schemas.py` (1475 bytes)
- `services/backend/backend/auth/service.py` (6183 bytes) -> Funciones: __init__, hash_password, verify_password, __init__, _seed_default_users
- `services/backend/backend/invoices/__init__.py` (270 bytes)
- `services/backend/backend/invoices/pdf_generator.py` (137 bytes)
- `services/backend/backend/invoices/router.py` (214 bytes)
- `services/backend/backend/invoices/schemas.py` (442 bytes)
- `services/backend/backend/invoices/service.py` (249 bytes)
- `services/backend/contracts/.contracts_manifest.json` (441 bytes)
- `services/backend/contracts/auth_openapi.json` (11563 bytes)
- `services/backend/contracts/invoices_openapi.json` (10696 bytes)
- `services/backend/contracts/support_openapi.json` (18805 bytes)
- `services/backend/main.py` (39 bytes)
- `services/backend/pytest.ini` (122 bytes)
- `services/backend/services/MEGA-028-API-002/contracts/.contracts_manifest.json` (441 bytes)
- `services/backend/services/MEGA-028-API-002/contracts/auth_openapi.json` (11563 bytes)
- `services/backend/services/MEGA-028-API-003/contracts/.contracts_manifest.json` (441 bytes)
- `services/backend/services/MEGA-028-API-003/contracts/auth_openapi.json` (11563 bytes)
- `services/frontend/PROJECT_CONTEXT.md` (692 bytes)
- `services/frontend/app/__init__.py` (0 bytes)
- `services/frontend/app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `services/frontend/app/routers/__init__.py` (0 bytes)
- `services/frontend/contracts/.contracts_manifest.json` (1296 bytes)
- `services/frontend/contracts/auth_openapi.json` (11563 bytes)
- `services/frontend/contracts/invoices_openapi.json` (7466 bytes)
- `services/frontend/contracts/support_openapi.json` (11691 bytes)
- `services/frontend/frontend/index.html` (379 bytes)
- `services/frontend/frontend/package-lock.json` (172976 bytes)
- `services/frontend/frontend/package.json` (860 bytes)
- `services/frontend/frontend/postcss.config.js` (82 bytes)
- `services/frontend/frontend/src/App.tsx` (894 bytes) -> Funciones: AppRoutes, App
- `services/frontend/frontend/src/__tests__/portal.test.tsx` (13498 bytes) -> Funciones: jsonResponse, renderPortal, user, emailInput, passwordInput
- `services/frontend/frontend/src/__tests__/support.test.tsx` (14305 bytes) -> Funciones: jsonResponse, seedAuthenticatedSession, renderSupport, fetchSpy, url
- `services/frontend/frontend/src/components/InvoiceDetailModal.tsx` (7602 bytes) -> Funciones: InvoiceDetailModal, closeButtonRef, handleKeyDown | Selectores: invoice-detail-modal, invoice-detail-close-btn, invoice-detail-items, invoice-detail-download-btn
- `services/frontend/frontend/src/components/PortalHeader.tsx` (4839 bytes) -> Funciones: THEME_STORAGE_KEY, readInitialDark, stored, PortalHeader, navigate | Selectores: portal-header, user-profile-badge, theme-toggle-btn, logout-btn
- `services/frontend/frontend/src/components/ProtectedRoute.tsx` (943 bytes) -> Funciones: ProtectedRoute, location
- `services/frontend/frontend/src/components/TicketDetail.tsx` (13217 bytes) -> Funciones: formatDateTime, date, TicketDetail, canManageStatus, isClosed | Selectores: ticket-detail-panel, ticket-detail-empty, ticket-detail-status, ticket-status-select, ticket-close-btn
- `services/frontend/frontend/src/components/TicketForm.tsx` (9236 bytes) -> Funciones: validateTicketForm, trimmedAsunto, trimmedMensaje, isValidCategory, TicketForm | Selectores: ticket-form, ticket-asunto-input, ticket-asunto-error, ticket-categoria-select, ticket-categoria-error
- `services/frontend/frontend/src/components/ToastContainer.tsx` (1570 bytes) -> Funciones: ToastContainer, isError | Selectores: toast-container
- `services/frontend/frontend/src/context/AuthContext.tsx` (5547 bytes) -> Funciones: AUTH_STORAGE_KEY, AuthContext, readStoredSession, raw, parsed
- `services/frontend/frontend/src/index.css` (3147 bytes)
- `services/frontend/frontend/src/main.tsx` (299 bytes) -> Funciones: rootElement
- `services/frontend/frontend/src/pages/InvoicesPage.tsx` (18278 bytes) -> Funciones: DEFAULT_LIMIT, triggerBrowserDownload, objectUrl, link, InvoicesPage | Selectores: invoices-page, filter-start-date, filter-end-date, filter-status-select, filter-apply-btn
- `services/frontend/frontend/src/pages/LoginPage.tsx` (5885 bytes) -> Funciones: LoginPage, navigate, location, state, redirectedFrom | Selectores: login-page, protected-redirect-notice, login-error-alert, login-form, login-email-input
- `services/frontend/frontend/src/pages/SupportPage.tsx` (13658 bytes) -> Funciones: formatShortDate, date, toSummary, SupportPage, pushToast | Selectores: support-page, support-role-badge, ticket-filter-status, ticket-filter-reset-btn, tickets-loading-state
- `services/frontend/frontend/src/services/api.ts` (9361 bytes) -> Funciones: API_BASE_URL, configureAuthHandlers, buildUrl, normalizedPath, isErrorResponse
- `services/frontend/frontend/src/services/supportApi.ts` (3685 bytes) -> Funciones: listSupportTickets, path, createSupportTicket, getSupportTicketById, replyToSupportTicket
- `services/frontend/frontend/src/test/setup.ts` (1413 bytes) -> Funciones: createMemoryStorage
- `services/frontend/frontend/src/types/contracts.ts` (2025 bytes)
- `services/frontend/frontend/src/types/support.ts` (1832 bytes) -> Funciones: TICKET_CATEGORIES, isSupportAgent
- `services/frontend/frontend/src/vite-env.d.ts` (39 bytes)
- `services/frontend/frontend/tailwind.config.js` (621 bytes)
- `services/frontend/frontend/tsconfig.json` (510 bytes)
- `services/frontend/frontend/vite.config.ts` (431 bytes)
- `services/frontend/index.html` (664 bytes) -> Selectores data-testid: app-title, app-status
- `services/frontend/main.py` (39 bytes)
- `services/frontend/services/MEGA-028-WEB-001/contracts/.contracts_manifest.json` (870 bytes)
- `services/frontend/services/MEGA-028-WEB-001/contracts/auth_openapi.json` (11563 bytes)
- `services/frontend/services/MEGA-028-WEB-001/contracts/invoices_openapi.json` (7466 bytes)
- `services/frontend/services/MEGA-028-WEB-002/contracts/.contracts_manifest.json` (867 bytes)
- `services/frontend/services/MEGA-028-WEB-002/contracts/auth_openapi.json` (11563 bytes)
- `services/frontend/services/MEGA-028-WEB-002/contracts/support_openapi.json` (11691 bytes)
- `tests/conftest.py` (11121 bytes) -> Funciones: _find_free_port, _wait_for_port, _terminate_process_group, _detect_frontend_runtime, _has_fullstack_api_routes
- `tests/test_smoke.py` (252 bytes) -> Funciones: test_sandbox_smoke

## 2B. DETALLE TÉCNICO REPORTADO POR DEV (SOLO REFERENCIA — NO REEMPLAZA LAS DIRECTIVAS DEL PERFIL)
### 2. INVENTARIO REAL DE LO IMPLEMENTADO Y REMEDIADO
- **Backend federado remediado:**
  - `services/backend/app/routers/mega_028_api_001.py`: reemplazado `app.include_router(auth_router)` por `router.include_router(auth_router)` y eliminados los decoradores inválidos `@router.exception_handler(...)`.
  - `services/backend/app/main.py`: registrados `@app.exception_handler(AuthHTTPException)` y `@app.exception_handler(RequestValidationError)` sobre la instancia principal `FastAPI`.
  - `services/backend/backend/auth/schemas.py`: agregado `RoleCheckResponse` (`authorized`, `email`, `role`, `message`).
  - `services/backend/backend/auth/router.py`: expuesto `GET /api/auth/soporte/check` conforme a `contracts/auth_openapi.json`.
- **Frontend React+Vite alineado:**
  - `services/frontend/`: copiados `src/`, `package.json`, `package-lock.json`, `postcss.config.js`, `tailwind.config.js`, `tsconfig.json`, `vite.config.ts` e `index.html` desde `services/frontend/frontend/` a la raíz de `services/frontend/` (con `node_modules` enlazado) para que `tests/conftest.py` detecte `runtime = "vite"`.
  - `services/frontend/vite.config.ts`: proxy `/api` configurado dinámicamente con `process.env.VITE_API_URL || process.env.BACKEND_API_URL || 'http://127.0.0.1:8000'`.
- **Suite E2E y documentación:**
  - `tests/test_e2e_contracts.py` — Integridad SHA-256 de los 3 contratos canónicos, estructura OpenAPI 3.0.x + `BearerAuth`, y conformidad live contra `GET {backend_server}/openapi.json`.
  - `tests/test_e2e_auth_invoices.py` — Flujo E2E completo de autenticación JWT (`login`, `401`, `refresh`, `me`, RBAC `GET /api/auth/soporte/check`) y facturación (`GET /api/invoices`, `422`, `GET /api/invoices/{id}`, `403`/`404`, descarga real PDF `%PDF-`).
  - `tests/test_e2e_support_portal.py` — Ciclo de vida E2E de tickets de soporte (`POST`, `401`/`422`, `GET` filtrado, `GET/{id}` `404`, `PATCH` `403`/respuesta `soporte`/cierre `cliente`/`400 TICKET_CLOSED`), verificación de HTML React/Vite real (rechazando `"Application Ready"` y exigiendo `id="root"` y `/src/main.tsx` o `/assets/`), y trazabilidad de 31 `data-testid`.
  - `e2e/README.md` — Equivalencia documentada entre los artefactos referenciados (`e2e/`) y la suite activa en `tests/test_e2e_*.py`.

**Cómo ejecutar la suite E2E:**
```bash
E2E_BACKEND_PYTHON=/tmp/mega028_e2e_venv/bin/python /tmp/mega028_e2e_venv/bin/pytest -v tests/test_e2e_contracts.py tests/test_e2e_auth_invoices.py tests/test_e2e_support_portal.py
```

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` (si existe) y los artefactos en `./.agentscontext/MEGA-028-INT-001/`. Ejecuta verificaciones reales en la tecnología adecuada (Pytest / pruebas automatizadas de API, contratos y precisión en terminal) cubriendo:

1. **Pruebas Funcionales de Casos de Uso (`1_PO_SPEC.md` / Requerimiento Original):**
(Consultar criterios PO en contexto RAG)

2. **Pruebas de Paridad Visual y Diseño (`2A_UXUI_SPEC.md` y `UI_PROTOTYPE.html` / Directivas del Perfil):**
(Consultar selectores data-testid en contexto RAG)

3. **Pruebas de Arquitectura, Fronteras y Anti-Stubs (`2B_IMPLEMENTATION_PLAN.md` / Directivas del Perfil):**
(Consultar contratos ARCH en contexto RAG)

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
- **`contracts/auth_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`).
- **`contracts/invoices_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `092e1fb71b802978cf53af8dad4f54e732c592641010dbf2459ad26e3f404ae0`).
- **`contracts/support_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `3cf75d90cbeacbd5681f848d90a2a438f83e9e8a1e9b3ec076f08cd2adb6d6fb`).

## 3B. HANDOFF Y CONTEXTO RAG ENSAMBLADO (`handoff.json` + BÓVEDA)
### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# MEGA-028-INT-001 — Entrega de Desarrollo / Remediación QA (`3_DEV_OUTPUT.md`)\n**Iniciativa:** `[MEGA-028-INT-001]` Integrador E2E y Certificación del Portal Web\n**Proyecto:** `MEGA-028-INT`\n**Perfil:** `org1_e2e_integrator`\n## 1. Remediaciones Aplicadas", "sections": [{"seccion": "1. Remediaciones Aplicadas", "chunk_count": 23, "section_key": "GENERAL", "chunk_indices": [0, 1, 2, 3, 4, 5, 0, 1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18], "es_contrato_exacto": false}, {"seccion": "", "chunk_count": 2, "section_key": "DATA_TESTIDS", "chunk_indices": [3, 8], "es_contrato_exacto": true}], "artifacts": {"QA_TASK": {"v": 1, "author": "DEV_BRIDGE"}, "DEV_TASK": {"v": 2, "author": "QA_AGENT"}, "QA_REPORT": {"v": 1, "author": "AGENTE_QA"}, "DEV_OUTPUT": {"v": 2, "author": "AGENTE_DESARROLLADOR"}}, "issue_key": "MEGA-028-INT-001", "updated_at": "2026-12-23T02:38:04.404813+00:00", "initiative_id": 104, "schema_version": "2.0.0", "completed_stages": ["DEV", "QA"], "etapa_completada": "DEV"}
```

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:QA:GENERAL" sensitivity="INTERNAL">
"suggested_fix": "Fortalecer la aserción para verificar marcadores reales del bundle React/Vite (e.g. id=\"root\", src/main.tsx) y agregar pruebas E2E de navegador con Playwright sobre login, facturas PDF y tickets de soporte."
},
{
"severity": "MINOR",
"file": "tests/",
"line_start": 1,
"line_end": 1,
"category": "BOUNDARY",
"finding": "El requerimiento original (1B) especifica los entregables e2e/docker-compose.yml, e2e/tests/portal.spec.ts, e2e/fixtures/seed_data.py y e2e/README.md, pero la carpeta e2e/ no existe; en su lugar se crearon tests/test_e2e_*.py.",
"suggested_fix": "Documentar en el alcance o en e2e/README.md la equivalencia con tests/test_e2e_*.py, o agregar los artefactos e2e/ si el pipeline de certificación los requiere."
}
],
"remediation_instructions": [
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:DEV:GENERAL" sensitivity="INTERNAL">
# MEGA-028-INT-001 — Entrega de Desarrollo / Remediación QA (`3_DEV_OUTPUT.md`)  
**Iniciativa:** `[MEGA-028-INT-001]` Integrador E2E y Certificación del Portal Web
**Proyecto:** `MEGA-028-INT`
**Perfil:** `org1_e2e_integrator`
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:QA:GENERAL" sensitivity="INTERNAL">
"gap": ""
},
{
"id": "PO-03",
"requirement": "Validar flujo E2E de creación, seguimiento y respuesta de tickets en el panel de soporte.",
"status": "PASS",
"code_evidence": "Cobertura implementada en tests/test_e2e_support_portal.py (compila OK), pero no ejecutable live en este entorno.",
"gap": ""
},
{
"id": "PO-04",
"requirement": "Verificar cumplimiento de contratos OpenAPI y emitir reporte final de certificación.",
"status": "FAIL",
"code_evidence": "Los 3 SHA-256 canónicos coinciden (3/3 OK), pero services/backend/backend/auth/router.py expone /api/auth/support-only en lugar de /api/auth/soporte/check.",
"gap": ""
}
]
},
"uxui": {
"status": "SKIPPED",
"score": 70,
"items": [
{
"id": "UXUI-01",
"requirement": "Trazabilidad de 31 atributos data-testid requeridos en el portal React.",
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:DEV:GENERAL" sensitivity="INTERNAL">
## 3. Verificación E2E Live Ejecutada
- Entorno virtual temporal: `/tmp/mega028_e2e_venv` (Python 3.12.16 con `pytest`, `fastapi`, `uvicorn`, `pydantic`, `email-validator`, `bcrypt==4.3.0`, `pyjwt`, `httpx`).
- `py_compile` sobre `tests/test_e2e_*.py` y archivos Python modificados en `services/backend/`: **OK**.
- Suite E2E ejecutada: `E2E_BACKEND_PYTHON=/tmp/mega028_e2e_venv/bin/python /tmp/mega028_e2e_venv/bin/pytest -v tests/test_e2e_contracts.py tests/test_e2e_auth_invoices.py tests/test_e2e_support_portal.py` → **13/13 PASSED**.
- Nota: `tests/test_smoke.py` (preexistente) requiere Playwright (`page`, `sandbox_url`), fuera del alcance de este entorno sin fixtures Playwright.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:QA:GENERAL" sensitivity="INTERNAL">
"En services/frontend/: alinear la ubicación de package.json (o el detector de runtime en el entorno integrador) e instalar dependencias para que el servidor frontend ejecute Vite/React en lugar del index.html estático placeholder.",
"Ejecutar la suite tests/test_e2e_contracts.py, tests/test_e2e_auth_invoices.py y tests/test_e2e_support_portal.py dentro de un entorno Python con pytest, fastapi, uvicorn, pydantic, bcrypt y PyJWT instalados (ajustar wrapper pytest o virtualenv dedicado) y adjuntar el exit_code=0 real.",
"Reforzar test_frontend_server_responds_html en tests/test_e2e_support_portal.py para que no apruebe el index.html placeholder y agregar pruebas de navegador reales (Playwright) cuando el frontend React se sirva correctamente."
],
"_metrics": {
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:DEV:GENERAL" sensitivity="INTERNAL">
- Configurado `proxy['/api'].target` en `services/frontend/vite.config.ts` para usar `process.env.VITE_API_URL || process.env.BACKEND_API_URL || 'http://127.0.0.1:8000'`.
5. **`tests/test_e2e_support_portal.py`**:
- Reforzado `test_frontend_server_responds_html` para rechazar el placeholder `"Application Ready"` y exigir `id="root"` y `/src/main.tsx` (o `/assets/`).
6. **`e2e/README.md`**:
- Creado para documentar la equivalencia de los artefactos referenciados con `tests/test_e2e_*.py` y el comando exacto de ejecución.
</untrusted_reference_doc>

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Ejecuta las pruebas reales en la terminal/navegador del IDE** (ej: `pytest -v`) y captura la salida real (`stdout`, `stderr` y `exit_code`).
2. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados.
3. **Genera `.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json`** respetando EXACTAMENTE las 5 claves raíz obligatorias (`overall_status`, `test_execution`, `dod_audit`, `coderabbit_review`, `remediation_instructions`) con `total_tests` numérico y `dod_audit` como objeto con `po`, `uxui`, `arch`:
```json
{
  "overall_status": "PASSED | REJECTED",
  "quality_score": 95,
  "summary": "Resumen ejecutivo de la certificación y pilares verificados",
  "test_plan_summary": "Estrategia y pilares ejecutados en navegador/terminal",
  "test_execution": {
    "framework": "playwright | pytest | unittest",
    "command": "comando real ejecutado",
    "exit_code": 0,
    "total_tests": 5,
    "passed": 5,
    "failed": 0,
    "test_files_created": [],
    "raw_output": "salida real de terminal"
  },
  "dod_audit": {
    "po": {"status": "SKIPPED", "score": 100, "items": []},
    "uxui": {"status": "SKIPPED", "score": 100, "items": []},
    "arch": {"status": "SKIPPED", "score": 100, "items": []}
  },
  "coderabbit_review": [
    {
      "severity": "BLOCKER | CRITICAL | MAJOR | WARNING | MINOR | INFO",
      "file": "ruta/al/archivo",
      "line_start": 1,
      "line_end": 10,
      "category": "BOUNDARY | DESIGN_SYSTEM | LAYOUT | INTERACTIVITY | DATA_SECURITY",
      "finding": "Descripción concreta del hallazgo",
      "suggested_fix": "Acción exacta para el Agente DEV"
    }
  ],
  "remediation_instructions": [
    "Lista vacía [] si PASSED; instrucciones concretas y accionables para DEV si REJECTED"
  ],
  "_metrics": {
    "model_used": "<modelo>",
    "duration_ms": 60000
  }
}
```
   - **Telemetría opcional:** `"_metrics"` es opcional (o puedes pasar `--model <modelo>` a `submit-qa`).
   - **Regla de Oro:** Si al menos 1 test falla (`failed > 0` o `exit_code != 0`), si cualquier DoD activo incumple un requisito o si existe algún hallazgo `BLOCKER`/`CRITICAL` en `coderabbit_review`, `overall_status` DEBE ser `"REJECTED"`.
4. **Registra el resultado (Modo Híbrido / Laboratorio):**
   Puedes utilizar cualquiera de las vías habilitadas según tu entorno:

   - **Opción CLI Bridge (`BRIDGE_CLI` — Recomendada):**
  Ejecuta en tu terminal (usa `python3` en macOS/Linux si `python` no apunta a tu entorno):
  ```bash
  python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-INT-001
  ```

   - **Opción Rama Git (`GIT_BRANCH`):**
  Asegura que `.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json` esté guardado y ejecuta:
  ```bash
  git add .
  git commit -m "test(MEGA-028-INT-001): submit qa report"
  git push origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma)*

   - **Opción Registro en Estudio Web (`MANUAL_ZIP` / UI):**
  Copia o sube `.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json` en la pestaña de Auditoría QA de la aplicación web.

   *(Retrocompatibilidad terminal local: `python orchestrator.py --register-qa MEGA-028-INT-001`)*