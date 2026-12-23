# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-WEB-002
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `./.agentscontext/MEGA-028-WEB-002`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, ejecutar verificaciones automatizadas reales en la terminal/navegador y registrar un veredicto objetivo en `.agentscontext/MEGA-028-WEB-002/4_QA_REPORT.json`.

## 1B. REQUERIMIENTO ORIGINAL DE LA INICIATIVA (FUENTE DE VERDAD)
Objetivo: Desarrollar el módulo frontend del panel de soporte integrado al portal consumiendo auth_openapi.json y support_openapi.json.
Archivos: frontend/src/services/supportApi.ts, frontend/src/pages/SupportPage.tsx, frontend/src/components/TicketForm.tsx, frontend/src/components/TicketDetail.tsx.
Criterios:
- Tipar modelos y llamadas HTTP según support_openapi.json reutilizando el token Bearer.
- Implementar formulario de creación de tickets con validaciones de asunto, categoría y mensaje.
- Renderizar tabla de tickets con filtro por estado y vista de detalle con historial.
- Permitir responder o cerrar tickets según el rol autenticado y probar componentes.
No hacer: No reimplementar AuthContext ni pantallas de login o facturas.

## 1C. DIRECTIVAS ESPECÍFICAS DEL PERFIL QA (`org1_frontend_react_vite`)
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
- `app/__init__.py` (0 bytes)
- `app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `app/routers/__init__.py` (0 bytes)
- `contracts/.contracts_manifest.json` (1296 bytes)
- `contracts/auth_openapi.json` (11563 bytes)
- `contracts/invoices_openapi.json` (7466 bytes)
- `contracts/support_openapi.json` (11691 bytes)
- `frontend/index.html` (379 bytes)
- `frontend/package-lock.json` (172976 bytes)
- `frontend/package.json` (860 bytes)
- `frontend/postcss.config.js` (82 bytes)
- `frontend/src/App.tsx` (894 bytes) -> Funciones: AppRoutes, App
- `frontend/src/__tests__/portal.test.tsx` (13498 bytes) -> Funciones: jsonResponse, renderPortal, user, emailInput, passwordInput
- `frontend/src/__tests__/support.test.tsx` (14305 bytes) -> Funciones: jsonResponse, seedAuthenticatedSession, renderSupport, fetchSpy, url
- `frontend/src/components/InvoiceDetailModal.tsx` (7602 bytes) -> Funciones: InvoiceDetailModal, closeButtonRef, handleKeyDown | Selectores: invoice-detail-modal, invoice-detail-close-btn, invoice-detail-items, invoice-detail-download-btn
- `frontend/src/components/PortalHeader.tsx` (4839 bytes) -> Funciones: THEME_STORAGE_KEY, readInitialDark, stored, PortalHeader, navigate | Selectores: portal-header, user-profile-badge, theme-toggle-btn, logout-btn
- `frontend/src/components/ProtectedRoute.tsx` (943 bytes) -> Funciones: ProtectedRoute, location
- `frontend/src/components/TicketDetail.tsx` (13217 bytes) -> Funciones: formatDateTime, date, TicketDetail, canManageStatus, isClosed | Selectores: ticket-detail-panel, ticket-detail-empty, ticket-detail-status, ticket-status-select, ticket-close-btn
- `frontend/src/components/TicketForm.tsx` (9236 bytes) -> Funciones: validateTicketForm, trimmedAsunto, trimmedMensaje, isValidCategory, TicketForm | Selectores: ticket-form, ticket-asunto-input, ticket-asunto-error, ticket-categoria-select, ticket-categoria-error
- `frontend/src/components/ToastContainer.tsx` (1570 bytes) -> Funciones: ToastContainer, isError | Selectores: toast-container
- `frontend/src/context/AuthContext.tsx` (5547 bytes) -> Funciones: AUTH_STORAGE_KEY, AuthContext, readStoredSession, raw, parsed
- `frontend/src/index.css` (3147 bytes)
- `frontend/src/main.tsx` (299 bytes) -> Funciones: rootElement
- `frontend/src/pages/InvoicesPage.tsx` (18278 bytes) -> Funciones: DEFAULT_LIMIT, triggerBrowserDownload, objectUrl, link, InvoicesPage | Selectores: invoices-page, filter-start-date, filter-end-date, filter-status-select, filter-apply-btn
- `frontend/src/pages/LoginPage.tsx` (5885 bytes) -> Funciones: LoginPage, navigate, location, state, redirectedFrom | Selectores: login-page, protected-redirect-notice, login-error-alert, login-form, login-email-input
- `frontend/src/pages/SupportPage.tsx` (13658 bytes) -> Funciones: formatShortDate, date, toSummary, SupportPage, pushToast | Selectores: support-page, support-role-badge, ticket-filter-status, ticket-filter-reset-btn, tickets-loading-state
- `frontend/src/services/api.ts` (9361 bytes) -> Funciones: API_BASE_URL, configureAuthHandlers, buildUrl, normalizedPath, isErrorResponse
- `frontend/src/services/supportApi.ts` (3685 bytes) -> Funciones: listSupportTickets, path, createSupportTicket, getSupportTicketById, replyToSupportTicket
- `frontend/src/test/setup.ts` (1413 bytes) -> Funciones: createMemoryStorage
- `frontend/src/types/contracts.ts` (2025 bytes)
- `frontend/src/types/support.ts` (1832 bytes) -> Funciones: TICKET_CATEGORIES, isSupportAgent
- `frontend/src/vite-env.d.ts` (39 bytes)
- `frontend/tailwind.config.js` (621 bytes)
- `frontend/tsconfig.json` (510 bytes)
- `frontend/vite.config.ts` (431 bytes)
- `index.html` (664 bytes) -> Selectores data-testid: app-title, app-status
- `main.py` (39 bytes)
- `services/MEGA-028-WEB-001/contracts/.contracts_manifest.json` (870 bytes)
- `services/MEGA-028-WEB-001/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-WEB-001/contracts/invoices_openapi.json` (7466 bytes)
- `services/MEGA-028-WEB-002/contracts/.contracts_manifest.json` (867 bytes)
- `services/MEGA-028-WEB-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-WEB-002/contracts/support_openapi.json` (11691 bytes)
- `tests/conftest.py` (891 bytes) -> Funciones: __init__, log_message, sandbox_url
- `tests/test_smoke.py` (252 bytes) -> Funciones: test_sandbox_smoke

## 2B. DETALLE TÉCNICO REPORTADO POR DEV (SOLO REFERENCIA — NO REEMPLAZA LAS DIRECTIVAS DEL PERFIL)
### 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
- **`frontend/src/types/support.ts`** *(Creado)*: Tipos estrictos derivados de `support_openapi.json` (`TicketStatus`, `TICKET_CATEGORIES`, `TicketCategory`, `TICKET_STATUS_LABELS`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketReply`, `TicketSummary`, `TicketDetail`, `TicketListResponse`, `TicketFormErrors`) y helper RBAC `isSupportAgent(role?: UserRole): boolean`.
- **`frontend/src/types/contracts.ts`** *(Modificado)*: Reexportación `export * from './support';` manteniendo intactos los tipos existentes de `auth_openapi.json` e `invoices_openapi.json`.
- **`frontend/src/services/api.ts`** *(Modificado)*: Exportación de `RequestOptions` y `requestJson<T>` manteniendo firma y comportamiento existente (inyección `Authorization: Bearer`, refresh `401`, `ApiError`).
- **`frontend/src/services/supportApi.ts`** *(Creado)*: Cliente HTTP tipado contra `support_openapi.json`:
  - `listSupportTickets(estado?)` -> `GET /api/support/tickets` / `?estado=`
  - `createSupportTicket(payload)` -> `POST /api/support/tickets`
  - `getSupportTicketById(id)` -> `GET /api/support/tickets/{id}`
  - `replyToSupportTicket(id, respuesta)` -> `PATCH /api/support/tickets/{id}`
  - `updateSupportTicketStatus(id, estado, actorRole)` -> `PATCH /api/support/tickets/{id}` (con guarda RBAC `isSupportAgent`)
  - `closeSupportTicket(id, actorRole)` -> `PATCH /api/support/tickets/{id}` con `{ estado: 'cerrado' }` (con guarda RBAC `isSupportAgent`)
- **`frontend/src/index.css`** *(Modificado)*: Tokens CSS semánticos Light/Dark mode para `TicketStatus` (`--status-abierto-*`, `--status-progreso-*`, `--status-resuelto-*`, `--status-cerrado-*`, `--danger-action-*`).
- **`frontend/src/components/TicketForm.tsx`** *(Creado)*: Formulario accesible con `validateTicketForm` (BR-02: asunto 1..100, categoría predefinida, mensaje 20..4000), contador de caracteres en vivo, estado loading y `data-testid` obligatorios (`ticket-form`, `ticket-asunto-input`, `ticket-asunto-error`, `ticket-categoria-select`, `ticket-categoria-error`, `ticket-mensaje-input`, `ticket-mensaje-error`, `ticket-submit-btn`).
- **`frontend/src/components/TicketDetail.tsx`** *(Creado)*: Vista de detalle e historial cronológico con `data-testid` obligatorios (`ticket-detail-panel`, `ticket-detail-empty`, `ticket-detail-status`, `ticket-detail-history`, `ticket-reply-item-{id}`, `ticket-reply-form`, `ticket-reply-input`, `ticket-reply-error`, `ticket-reply-submit-btn`, `ticket-status-select`, `ticket-close-btn`, `ticket-closed-notice`). Controles `ticket-status-select` y `ticket-close-btn` se renderizan únicamente cuando `isSupportAgent(currentUserRole) && ticket.estado !== 'cerrado'`.
- **`frontend/src/pages/SupportPage.tsx`** *(Creado)*: Página de ruta protegida `/support` integrando `PortalHeader`, `support-role-badge`, `TicketForm`, tabla filtrable (`ticket-filter-status`, `ticket-filter-reset-btn`, `tickets-loading-state`, `tickets-empty-state`, `tickets-table`, `ticket-row-{id}`, `ticket-status-{id}`, `ticket-view-btn-{id}`), `TicketDetail` y `ToastContainer`.
- **`frontend/src/components/PortalHeader.tsx`** *(Modificado)*: Navegación accesible `<nav aria-label="Navegación principal">` con enlaces `<Link>` a `/invoices` ("Facturas") y `/support` ("Soporte") con `aria-current="page"`, preservando todos los `data-testid` previos (`portal-header`, `user-profile-badge`, `theme-toggle-btn`, `logout-btn`).
- **`frontend/src/App.tsx`** *(Modificado)*: Ruta protegida `<Route path="/support" element={<SupportPage />} />` dentro de `<Route element={<ProtectedRoute />}>`.
- **`frontend/src/__tests__/support.test.tsx`** *(Creado)*: Suite Vitest + React Testing Library con 5 pruebas unitarias/integración.

**Compilación y pruebas ejecutadas en `frontend/`:**
- `npm run typecheck` (`tsc --noEmit`): EXIT 0
- `npm test` (`vitest run`): 2 archivos pasados (`portal.test.tsx` 7/7, `support.test.tsx` 5/5), 12/12 tests OK
- `npm run build` (`tsc --noEmit && vite build`): EXIT 0

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` (si existe) y los artefactos en `./.agentscontext/MEGA-028-WEB-002/`. Ejecuta verificaciones reales en la tecnología adecuada (Playwright E2E y pruebas funcionales de interfaz) cubriendo:

1. **Pruebas Funcionales de Casos de Uso (`1_PO_SPEC.md` / Requerimiento Original):**
## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)  
```gherkin
Feature: Gestión de Panel de Soporte en el Portal Web
  Como usuario del portal
  Quiero interactuar con el módulo de soporte frontend
  Para gestionar mis solicitudes de ayuda cumpliendo con las reglas de negocio y contratos OpenAPI

  Scenario: Creación exitosa de un ticket de soporte (Happy Path)
    Given que el usuario está autenticado en el portal con un token Bearer válido
    And se encuentra en la ruta "/support" visualizando "SupportPage.tsx"
    When completa el formulario "TicketForm.tsx" con Asunto "Error de acceso", Categoría "Técnico" y Mensaje "No puedo ingresar al módulo de pagos desde esta mañana"
    And hace clic en el botón "Enviar Ticket"
    Then el sistema realiza una petición HTTP POST tipada según "support_openapi.json" incluyendo el token Bearer
    And el ticket se crea exitosamente mostrando un mensaje de confirmación en pantalla
    And el nuevo ticket aparece listado en la tabla de tickets del usuario

  Scenario: Validación de campos obligatorios en la creación de tickets (Edge Case 1)
    Given que el usuario se encuentra en el componente "TicketForm.tsx"
    When intenta enviar el formulario dejando el campo "Asunto" vacío y el "Mensaje" con menos de 20 caracteres
    Then el sistema bloquea el envío de la petición HTTP
    And muestra mensajes de error inline indicando que el asunto es obligatorio y el mensaje debe tener al menos 20 caracteres

  Scenario: Restricción de permisos para cerrar tickets según el rol (Edge Case 2)
    Given que el usuario autenticado tiene el rol de Cliente estándar (sin privilegios de agente)
    When accede al detalle de un ticket abierto en "TicketDetail.tsx"
    Then el botón o acción para "Cerrar Ticket" no se renderiza en la interfaz
    And el sistema previene cualquier intento de consumir el endpoint de cierre de ticket

  Scenario: Accesibilidad y navegación por teclado en el Panel de Soporte (Requisito No Funcional)
    Given que el usuario accede al panel de soporte "SupportPage.tsx" utilizando un lector de pantalla o navegación por teclado
    When navega a través de la tabla de tickets y el formulario utilizando la tecla Tab
    Then todos los elementos interactivos, filtros, campos de entrada y botones deben poseer etiquetas ARIA descriptivas y un indicador visual de foco claro cumpliendo con las directrices WCAG 2.1 AA
```

2. **Pruebas de Paridad Visual y Diseño (`2A_UXUI_SPEC.md` y `UI_PROTOTYPE.html` / Directivas del Perfil):**
## 5. Tabla Obligatoria de Selectores `data-testid`  
| Selector `data-testid` | Componente / Elemento | Contrato / Escenario Gherkin Asociado |
| --- | --- | --- |
| `support-page` | Contenedor principal de `SupportPage.tsx` | Ruta `/support` y navegación WCAG |
| `support-role-badge` | Insignia de rol activo (`cliente` / `soporte`) | Control visual RBAC (BR-03) |
| `theme-toggle-btn` | Interruptor Light/Dark Mode | Soporte Dark Mode |
| `ticket-form` | Formulario `TicketForm.tsx` | `POST /api/support/tickets` (`TicketCreateRequest`) |
| `ticket-asunto-input` | Input de "Asunto" (1..100 chars) | BR-02 / Happy Path / Edge Case 1 |
| `ticket-asunto-error` | Error inline de validación de Asunto | Edge Case 1 ("Asunto es obligatorio") |
| `ticket-categoria-select` | Selector de "Categoría" predefinida | BR-02 (`tecnico`, `acceso`, `facturacion`, `general`) |
| `ticket-categoria-error` | Error inline de validación de Categoría | BR-02 |
| `ticket-mensaje-input` | Textarea de "Mensaje" (`descripcion`, >=20 chars) | BR-02 / Happy Path / Edge Case 1 |
| `ticket-mensaje-error` | Error inline de validación de Mensaje | Edge Case 1 ("al menos 20 caracteres") |
| `ticket-submit-btn` | Botón "Enviar Ticket" | Dispara `POST /api/support/tickets` |
| `ticket-filter-status` | Select de filtro por `estado` | `GET /api/support/tickets?estado=` |
| `ticket-filter-reset-btn` | Botón "Limpiar filtro" | Restablece filtro a todos |
| `tickets-loading-state` | Skeleton de carga de tabla | Estado Loading |
| `tickets-empty-state` | Estado vacío sin resultados | Estado Empty |
| `tickets-table` | Tabla de tickets de soporte | `TicketListResponse.items` |
| `ticket-row-{id}` | Fila de ticket en la tabla | `TicketSummary.id` |
| `ticket-status-{id}` | Badge de estado en la fila | `TicketSummary.estado` |
| `ticket-view-btn-{id}` | Botón "Ver detalle" por fila | `GET /api/support/tickets/{id}` |
| `ticket-detail-panel` | Contenedor de `TicketDetail.tsx` | Vista de detalle con historial |
| `ticket-detail-empty` | Placeholder cuando no hay ticket seleccionado | Estado Idle |
| `ticket-detail-status` | Badge de estado del ticket activo | `TicketDetail.estado` |
| `ticket-detail-history` | Lista cronológica de respuestas | `TicketDetail.respuestas` (`TicketReply[]`) |
| `ticket-reply-item-{id}` | Mensaje individual del historial | `TicketReply.id` |
| `ticket-reply-form` | Formulario para responder ticket | `PATCH /api/support/tickets/{id}` |
| `ticket-reply-input` | Textarea de nueva respuesta | `TicketUpdateRequest.respuesta` |
| `ticket-reply-error` | Error inline de respuesta vacía | Validación de respuesta |
| `ticket-reply-submit-btn` | Botón "Enviar Respuesta" | Envía `respuesta` |
| `ticket-status-select` | Select de cambio de estado (solo rol `soporte`) | `TicketUpdateRequest.estado` |
| `ticket-close-btn` | Botón "Cerrar Ticket" (**solo rol `soporte`** y no cerrado) | Edge Case 2 (ausente en DOM para `cliente`) |
| `ticket-closed-notice` | Banner informativo cuando `estado === 'cerrado'` | Inmutabilidad de tickets cerrados |
| `toast-container` | Contenedor `aria-live="polite"` de notificaciones | Feedback no bloqueante |
| `toast-success` | Toast de éxito (creación, respuesta, cierre) | Happy Path |
| `toast-error` | Toast de error HTTP (`400`/`401`/`403`/`404`) | Manejo de errores API |

3. **Pruebas de Arquitectura, Fronteras y Anti-Stubs (`2B_IMPLEMENTATION_PLAN.md` / Directivas del Perfil):**
## 2. Contratos de Datos y Esquema de Estado  
### 2.1 Tipos TypeScript Derivados de `support_openapi.json` y `auth_openapi.json` (`frontend/src/types/support.ts` reexportado desde `frontend/src/types/contracts.ts`)  
Todos los modelos derivan estrictamente de los contratos sellados `auth_openapi.json` y `support_openapi.json` (BR-04, prohibido el uso de `any` o estructuras ad-hoc):  
```ts
import type { UserRole } from './contracts';

export type TicketStatus = 'abierto' | 'en_progreso' | 'resuelto' | 'cerrado';

export const TICKET_CATEGORIES = [
  { value: 'tecnico', label: 'Técnico' },
  { value: 'acceso', label: 'Acceso' },
  { value: 'facturacion', label: 'Facturación' },
  { value: 'general', label: 'General' },
] as const;

export type TicketCategory = (typeof TICKET_CATEGORIES)[number]['value'];

export interface TicketCreateRequest {
  asunto: string;
  descripcion: string;
  categoria?: TicketCategory;
}

export interface TicketUpdateRequest {
  respuesta?: string | null;
  estado?: TicketStatus;
}

export interface TicketReply {
  id: string;
  author_id: string;
  author_email: string;
  author_role: UserRole;
  mensaje: string;
  created_at: string; // ISO 8601 date-time
}

export interface TicketSummary {
  id: string;
  asunto: string;
  categoria: string;
  estado: TicketStatus;
  owner_id: string;
  owner_email: string;
  created_at: string; // ISO 8601 date-time
  updated_at: string; // ISO 8601 date-time
}

export interface TicketDetail extends TicketSummary {
  descripcion: string;
  respuestas: TicketReply[];
}

export interface TicketListResponse {
  items: TicketSummary[];
  total: number;
}

export interface TicketFormErrors {
  asunto?: string;
  categoria?: string;
  mensaje?: string;
}

```

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
- **`services/MEGA-028-WEB-002/contracts/auth_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`).
- **`services/MEGA-028-WEB-002/contracts/support_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `3cf75d90cbeacbd5681f848d90a2a438f83e9e8a1e9b3ec076f08cd2adb6d6fb`).

## 3B. HANDOFF Y CONTEXTO RAG ENSAMBLADO (`handoff.json` + BÓVEDA)
### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "", "sections": [{"section_key": "API_CONTRACTS", "es_contrato_exacto": true}, {"section_key": "TRACEABILITY_MATRIX", "es_contrato_exacto": true}, {"section_key": "DEV_DELIVERABLE", "es_contrato_exacto": true}, {"section_key": "BUSINESS_RULES", "es_contrato_exacto": true}, {"section_key": "ACCEPTANCE_CRITERIA", "es_contrato_exacto": true}, {"section_key": "DESIGN_TOKENS", "es_contrato_exacto": true}, {"section_key": "DATA_TESTIDS", "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "DEV_TASK": {"v": 1, "author": "DEV_BRIDGE"}, "ARCH_PLAN": {"v": 1, "author": "HUMANO_MANUAL"}, "UXUI_SPEC": {"v": 1, "author": "HUMANO_MANUAL"}, "DEV_OUTPUT": {"v": 1, "author": "AGENTE_DESARROLLADOR"}, "UI_PROTOTYPE": {"v": 1, "author": "HUMANO_MANUAL"}}, "issue_key": "MEGA-028-WEB-002", "updated_at": "2026-12-23T02:22:02.102207+00:00", "initiative_id": 103, "schema_version": "2.0.0", "completed_stages": ["ARCH", "DEV", "PO", "UXUI"], "etapa_completada": "DEV"}
```

### SECCIONES CONTRACTUALES ADICIONALES
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** usuario autenticado del portal (Cliente o Agente de Soporte)
**Quiero** acceder a un panel de soporte integrado en el frontend
**Para** crear, consultar, filtrar, responder y cerrar tickets de soporte de manera eficiente y segura, sin salir de la plataforma.

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
* **BR-01: Autenticación de Solicitudes (Bearer Token):** Todas las peticiones HTTP realizadas desde `supportApi.ts` hacia el backend deben inyectar automáticamente el token Bearer vigente obtenido desde el `AuthContext` existente en el header `Authorization`.
* **BR-02: Validación Estricta del Formulario de Tickets:** El formulario `TicketForm.tsx` no permitirá el envío si el campo "Asunto" está vacío o excede los 100 caracteres, si la "Categoría" no es seleccionada de una lista predefinida en el esquema, o si el "Mensaje" principal tiene menos de 20 caracteres.

* **BR-03: Control de Acceso por Roles para Acciones:** La opción para "Cerrar Ticket" solo estará habilitada visualmente y permitida a nivel funcional para usuarios con rol de Agente (`ROLE_SUPPORT_AGENT` o superior). Los clientes solo podrán crear tickets, visualizarlos y responderlos.
* **BR-04: Sincronización y Tipado con OpenAPI:** Los modelos de datos y los métodos del cliente HTTP deben derivar estrictamente de las especificaciones definidas en `support_openapi.json`, prohibiendo el uso de tipos `any` o interfaces ad-hoc no validadas contra el contrato.

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Creación exitosa de un ticket de soporte (Happy Path) | `support-page`, `ticket-form`, `ticket-asunto-input`, `ticket-categoria-select`, `ticket-mensaje-input`, `ticket-submit-btn`, `toast-container`, `toast-success`, `tickets-table`, `ticket-row-{id}`, `ticket-status-{id}` | Usuario autenticado en `/support` completa Asunto `"Error de acceso"`, Categoría `"tecnico"` ("Técnico") y Mensaje >= 20 caracteres y pulsa `ticket-submit-btn` (`TicketForm.handleSubmit` -> `supportApi.createSupportTicket`) | Se envía `POST /api/support/tickets` con header `Authorization: Bearer ...` y cuerpo `TicketCreateRequest` (`asunto`, `categoria`, `descripcion`); se muestra `toast-success`, se resetea el formulario y el ticket aparece en `tickets-table` con estado `abierto` |
| Validación de campos obligatorios en la creación de tickets (Edge Case 1) | `ticket-form`, `ticket-asunto-input`, `ticket-asunto-error`, `ticket-categoria-select`, `ticket-categoria-error`, `ticket-mensaje-input`, `ticket-mensaje-error`, `ticket-submit-btn` | Usuario deja Asunto vacío y escribe un Mensaje menor a 20 caracteres y pulsa `ticket-submit-btn` (`validateTicketForm`) | Se bloquea cualquier llamada HTTP (`fetch` no se invoca); se renderizan `ticket-asunto-error` ("El asunto es obligatorio.") y `ticket-mensaje-error` ("El mensaje debe tener al menos 20 caracteres.") con `role="alert"` y `aria-invalid="true"` |
| Restricción de permisos para cerrar tickets según el rol (Edge Case 2) | `support-role-badge`, `ticket-view-btn-{id}`, `ticket-detail-panel`, `ticket-detail-status`, `ticket-reply-form`, `ticket-close-btn` (ausente en DOM), `ticket-status-select` (ausente en DOM) | Usuario con rol `cliente` selecciona un ticket abierto en `TicketDetail.tsx` (`isSupportAgent('cliente') === false`) | `ticket-close-btn` y `ticket-status-select` no existen en el DOM; `closeSupportTicket` bloquea programáticamente el consumo del endpoint `PATCH` con `estado: 'cerrado'` lanzando `ApiError(403)` |
| Accesibilidad y navegación por teclado en el Panel de Soporte (Requisito No Funcional) | `support-page`, `theme-toggle-btn`, `ticket-filter-status`, `ticket-filter-reset-btn`, `ticket-view-btn-{id}`, `ticket-asunto-input`, `ticket-categoria-select`, `ticket-mensaje-input`, `ticket-submit-btn`, `ticket-reply-input`, `ticket-reply-submit-btn` | Usuario navega secuencialmente con tecla `Tab` entre filtro, tabla, `TicketForm` y `TicketDetail` | Todos los controles tienen `<label htmlFor>` o `aria-label` descriptivo, `aria-required`/`aria-invalid`/`aria-describedby` correctos, foco visible (`focus-ring` WCAG 2.1 AA) y orden de tabulación lógico |
| Filtrado por estado, historial de respuestas y cierre por agente (Criterios de alcance y BR-03) | `ticket-filter-status`, `ticket-filter-reset-btn`, `tickets-loading-state`, `tickets-empty-state`, `ticket-detail-history`, `ticket-reply-item-{id}`, `ticket-reply-input`, `ticket-reply-error`, `ticket-reply-submit-btn`, `ticket-status-select`, `ticket-close-btn`, `ticket-closed-notice`, `toast-error` | Cambio en `ticket-filter-status` (`listSupportTickets(estado)`), envío en `ticket-reply-form` (`replyToSupportTicket`) o clic en `ticket-close-btn` con rol `soporte` (`closeSupportTicket`) | Filtra invocando `GET /api/support/tickets?estado=...`; agrega respuesta a `ticket-detail-history`; al cerrar (rol `soporte`) actualiza estado a `cerrado`, muestra `ticket-closed-notice` y oculta acciones de edición |

#### [DEV:DEV_DELIVERABLE]
## Archivos Modificados (mínimos y retrocompatibles)
- `frontend/src/types/contracts.ts` — Añadido `export * from './support';`.
- `frontend/src/services/api.ts` — Exportados `RequestOptions` y `requestJson<T>` sin cambiar firma ni comportamiento.
- `frontend/src/index.css` — Añadidos tokens CSS Light/Dark para `TicketStatus` y `.danger-action`.
- `frontend/src/components/PortalHeader.tsx` — Añadida barra `<nav aria-label="Navegación principal">` con enlaces a `/invoices` ("Facturas") y `/support` ("Soporte") con `aria-current="page"`.
- `frontend/src/App.tsx` — Registrada ruta protegida `/support` dentro de `<ProtectedRoute />`.

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:PO:GENERAL" sensitivity="INTERNAL">
# MEGA-028-WEB-002 Especificación de Producto (PO Spec)  
## 1. Resumen Ejecutivo y Alcance
Desarrollo del módulo frontend para el Panel de Soporte integrado en el portal existente, consumiendo los contratos de API especificados en `auth_openapi.json` y `support_openapi.json`.  
El alcance incluye la gestión de tipos basados en contratos, un servicio tipado para llamadas HTTP reutilizando el token de autenticación Bearer existente, la implementación del formulario de creación de tickets, una tabla de visualización con filtros por estado, la vista de detalle con historial de interacciones, y la capacidad de responder o cerrar tickets en función de los permisos del rol autenticado. Quedan excluidos explícitamente la reimplementación de `AuthContext`, pantallas de login y módulos de facturas.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:DEV:GENERAL" sensitivity="INTERNAL">
## Archivos Creados
- `frontend/src/types/support.ts` — Tipos estrictos derivados de `support_openapi.json`, constantes `TICKET_CATEGORIES` / `TICKET_STATUS_LABELS` y helper RBAC `isSupportAgent(role)`.
- `frontend/src/services/supportApi.ts` — Cliente HTTP tipado reutilizando `requestJson` y `ApiError` de `api.ts` con guarda RBAC programática (`ApiError(403)`) para `updateSupportTicketStatus` y `closeSupportTicket`.
- `frontend/src/components/TicketForm.tsx` — Formulario de creación accesible con validación BR-02 (`validateTicketForm`), contador de caracteres y `data-testid` obligatorios.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`frontend/src/services/api.ts`** *(Modificar — mínimo y retrocompatible)*: Exportar la función interna autenticada `requestJson` (o un helper equivalente que ya inyecta `Authorization: Bearer`, maneja refresh `401` y lanza `ApiError`) para que `supportApi.ts` la reutilice directamente sin duplicar lógica de autenticación.
* **`frontend/src/services/supportApi.ts`** *(Crear)*: Servicio HTTP tipado para el módulo de soporte (`listSupportTickets`, `createSupportTicket`, `getSupportTicketById`, `replyToSupportTicket`, `updateSupportTicketStatus`, `closeSupportTicket`) consumiendo exclusivamente las rutas de `support_openapi.json` y aplicando guarda funcional RBAC en acciones exclusivas de agente.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-WEB/  
* **`frontend/src/types/support.ts`** *(Crear)*: Define los tipos estrictos derivados de `support_openapi.json` (`TicketStatus`, `TICKET_CATEGORIES`, `TicketCategory`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketReply`, `TicketSummary`, `TicketDetail`, `TicketListResponse`, `TicketFormErrors`) y el helper RBAC `isSupportAgent(role)`.
* **`frontend/src/types/contracts.ts`** *(Modificar)*: Reexportar todos los tipos de `./support` sin alterar ninguna interfaz existente de `auth_openapi.json` ni `invoices_openapi.json`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:DEV:GENERAL" sensitivity="INTERNAL">
- `frontend/src/components/TicketDetail.tsx` — Detalle de ticket con historial cronológico, respuesta inline, aviso de cerrado (`ticket-closed-notice`) y controles exclusivos para rol `soporte` (`ticket-status-select`, `ticket-close-btn`).
- `frontend/src/pages/SupportPage.tsx` — Página protegida `/support` con filtro por estado, tabla de tickets, estados loading/empty, `TicketForm`, `TicketDetail` y `ToastContainer`.
- `frontend/src/__tests__/support.test.tsx` — Suite de 5 pruebas automatizadas cubriendo Happy Path, Edge Case 1, Edge Case 2 (RBAC cliente), flujo agente `soporte`, filtrado/respuestas/cierre y accesibilidad WCAG 2.1 AA.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
2. **Definir los tipos OpenAPI de soporte (`frontend/src/types/support.ts` y `frontend/src/types/contracts.ts`):**
* Crear `frontend/src/types/support.ts` con todas las interfaces y constantes de la Sección 2.1 más `isSupportAgent(role?: UserRole): boolean`.
* Agregar `export * from './support';` en `frontend/src/types/contracts.ts`.  
3. **Exponer el helper HTTP autenticado y construir `frontend/src/services/supportApi.ts`:**
* En `frontend/src/services/api.ts`, exportar `requestJson` (si actualmente es privada) manteniendo exactamente su firma y comportamiento existente.
* Crear `frontend/src/services/supportApi.ts` importando `requestJson` y `ApiError` desde `./api`, implementando:
</untrusted_reference_doc>

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Ejecuta las pruebas reales en la terminal/navegador del IDE** (ej: `npx playwright test / pytest ./tests/ -v`) y captura la salida real (`stdout`, `stderr` y `exit_code`).
2. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados.
3. **Genera `.agentscontext/MEGA-028-WEB-002/4_QA_REPORT.json`** respetando EXACTAMENTE las 5 claves raíz obligatorias (`overall_status`, `test_execution`, `dod_audit`, `coderabbit_review`, `remediation_instructions`) con `total_tests` numérico y `dod_audit` como objeto con `po`, `uxui`, `arch`:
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
    "po": {"status": "PASSED", "score": 100, "items": [{"id": "PO-1", "requirement": "...", "status": "PASS", "code_evidence": "..."}]},
    "uxui": {"status": "PASSED", "score": 100, "items": [{"id": "UX-1", "requirement": "...", "status": "PASS", "code_evidence": "..."}]},
    "arch": {"status": "PASSED", "score": 100, "items": [{"id": "AR-1", "requirement": "...", "status": "PASS", "code_evidence": "..."}]}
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
  python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-WEB-002
  ```

   - **Opción Rama Git (`GIT_BRANCH`):**
  Asegura que `.agentscontext/MEGA-028-WEB-002/4_QA_REPORT.json` esté guardado y ejecuta:
  ```bash
  git add .
  git commit -m "test(MEGA-028-WEB-002): submit qa report"
  git push origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma)*

   - **Opción Registro en Estudio Web (`MANUAL_ZIP` / UI):**
  Copia o sube `.agentscontext/MEGA-028-WEB-002/4_QA_REPORT.json` en la pestaña de Auditoría QA de la aplicación web.

   *(Retrocompatibilidad terminal local: `python orchestrator.py --register-qa MEGA-028-WEB-002`)*