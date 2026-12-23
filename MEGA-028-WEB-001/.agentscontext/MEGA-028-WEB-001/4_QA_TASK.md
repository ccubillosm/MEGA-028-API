# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-WEB-001
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `./.agentscontext/MEGA-028-WEB-001`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, ejecutar verificaciones automatizadas reales en la terminal/navegador y registrar un veredicto objetivo en `.agentscontext/MEGA-028-WEB-001/4_QA_REPORT.json`.

## 1B. REQUERIMIENTO ORIGINAL DE LA INICIATIVA (FUENTE DE VERDAD)
Objetivo: Desarrollar la aplicación base React+TS del portal con login, rutas protegidas, consulta de facturas y descarga de comprobantes.
Archivos: frontend/src/services/api.ts, frontend/src/context/AuthContext.tsx, frontend/src/components/ProtectedRoute.tsx, frontend/src/pages/LoginPage.tsx, frontend/src/pages/InvoicesPage.tsx.
Criterios:
- Implementar cliente API con token Bearer y tipos basados en auth_openapi.json e invoices_openapi.json.
- Construir pantalla de Login, gestión de sesión y protección de rutas privadas.
- Mostrar listado de facturas con filtro por fechas, estado y detalle.
- Habilitar botón de descarga de comprobante PDF manejando estados de carga y error.
No hacer: No implementar la UI del panel de soporte ni modificar contratos backend.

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
- `frontend/src/App.tsx` (783 bytes) -> Funciones: AppRoutes, App
- `frontend/src/__tests__/portal.test.tsx` (13498 bytes) -> Funciones: jsonResponse, renderPortal, user, emailInput, passwordInput
- `frontend/src/components/InvoiceDetailModal.tsx` (7602 bytes) -> Funciones: InvoiceDetailModal, closeButtonRef, handleKeyDown | Selectores: invoice-detail-modal, invoice-detail-close-btn, invoice-detail-items, invoice-detail-download-btn
- `frontend/src/components/PortalHeader.tsx` (3670 bytes) -> Funciones: THEME_STORAGE_KEY, readInitialDark, stored, PortalHeader, navigate | Selectores: portal-header, user-profile-badge, theme-toggle-btn, logout-btn
- `frontend/src/components/ProtectedRoute.tsx` (943 bytes) -> Funciones: ProtectedRoute, location
- `frontend/src/components/ToastContainer.tsx` (1570 bytes) -> Funciones: ToastContainer, isError | Selectores: toast-container
- `frontend/src/context/AuthContext.tsx` (5547 bytes) -> Funciones: AUTH_STORAGE_KEY, AuthContext, readStoredSession, raw, parsed
- `frontend/src/index.css` (1963 bytes)
- `frontend/src/main.tsx` (299 bytes) -> Funciones: rootElement
- `frontend/src/pages/InvoicesPage.tsx` (18278 bytes) -> Funciones: DEFAULT_LIMIT, triggerBrowserDownload, objectUrl, link, InvoicesPage | Selectores: invoices-page, filter-start-date, filter-end-date, filter-status-select, filter-apply-btn
- `frontend/src/pages/LoginPage.tsx` (5885 bytes) -> Funciones: LoginPage, navigate, location, state, redirectedFrom | Selectores: login-page, protected-redirect-notice, login-error-alert, login-form, login-email-input
- `frontend/src/services/api.ts` (9347 bytes) -> Funciones: API_BASE_URL, configureAuthHandlers, buildUrl, normalizedPath, isErrorResponse
- `frontend/src/test/setup.ts` (1413 bytes) -> Funciones: createMemoryStorage
- `frontend/src/types/contracts.ts` (1952 bytes)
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
- **`frontend/package.json`**: Dependencias React 18, TypeScript 5.7, Vite 6, Tailwind CSS 3.4, React Router 6, Vitest 2.1 y Testing Library (`dev`, `build`, `preview`, `test`, `test:watch`, `typecheck`).
- **`frontend/tsconfig.json`**: TypeScript estricto (`strict: true`, `noUnusedLocals: true`, `noUnusedParameters: true`, `noFallthroughCasesInSwitch: true`, sin referencia a `tsconfig.node.json`).
- **`frontend/vite.config.ts`**: Plugin React, proxy `/api` → `http://127.0.0.1:8000` y Vitest con `jsdom` y `setupFiles: './src/test/setup.ts'`.
- **`frontend/index.html` / `frontend/src/vite-env.d.ts` / `frontend/src/index.css`**: SPA raíz, tipos `vite/client` y variables CSS Light/Dark Mode WCAG 2.1 AA (`--bg-canvas`, `--bg-surface`, `--border-subtle`, `--text-primary`, `--text-secondary`, `--brand-primary`, `--brand-hover`, `--status-*`), foco visible y animación `.spinner`.
- **`frontend/src/types/contracts.ts`**: Tipos derivados 1:1 de `services/MEGA-028-WEB-001/contracts/auth_openapi.json` e `invoices_openapi.json` (`UserRole`, `LoginRequest`, `RefreshTokenRequest`, `TokenResponse`, `UserResponse`, `ValidationErrorItem`, `HTTPValidationError`, `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse`, `InvoiceListQuery`, `ErrorResponse`, `ReceiptDownloadResult`).
- **`frontend/src/services/api.ts`**: Cliente HTTP real basado en `fetch` con `API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'`. Inyección automática `Authorization: Bearer` (BR-01), refresh single-flight (`refreshInFlight`) ante `401`, clase `ApiError`, y endpoints exactos `postLogin`, `postRefreshToken`, `getCurrentUser`, `getInvoices`, `getInvoiceDetail`, `downloadInvoiceReceipt` (lectura de `Content-Disposition` y fallback `factura_${id}.pdf`). Sin mocks ni endpoints de soporte (BR-05).
- **`frontend/src/context/AuthContext.tsx`**: `AuthProvider` y `useAuth`, persistencia en `sessionStorage` (`portal_auth_session`), verificación de expiración, hidratación con `GET /api/auth/me`, `login`, `logout('manual' | 'expired')` y `sessionNotice`.
- **`frontend/src/components/ProtectedRoute.tsx`**: Guard de rutas privadas (BR-02) con estado accesible `role="status"` durante `isInitializing` y redirección `<Navigate to="/login" replace state={{ redirectedFrom: location.pathname }} />`.
- **`frontend/src/components/PortalHeader.tsx`**: Barra superior (`portal-header`), `user-profile-badge`, `theme-toggle-btn` (Light/Dark Mode) y `logout-btn`, sin referencias a soporte (BR-05).
- **`frontend/src/components/ToastContainer.tsx`**: Contenedor `toast-container` (`aria-live="polite"`) con `toast-error` (`role="alert"`) y `toast-success` (`role="status"`).
- **`frontend/src/components/InvoiceDetailModal.tsx`**: Modal accesible (`invoice-detail-modal`, `role="dialog"`, `aria-modal="true"`, cierre por `Escape` y `invoice-detail-close-btn`), tabla `invoice-detail-items`, desglose neto/impuesto/total y `invoice-detail-download-btn`.
- **`frontend/src/pages/LoginPage.tsx`**: Pantalla `login-page`, `login-form`, `login-email-input`, `login-password-input`, `login-submit-btn`, `login-error-alert` (`aria-live="assertive"`), `protected-redirect-notice`, navegación lógica con `Tab` y etiquetas ARIA.
- **`frontend/src/pages/InvoicesPage.tsx`**: Pantalla `invoices-page`, filtros simultáneos (`filter-start-date`, `filter-end-date`, `filter-status-select`, `filter-apply-btn`, `filter-reset-btn`, `filter-date-error`), estados `invoices-loading-state` y `invoices-empty-state`, tabla `invoices-table` (`invoice-row-{id}`, `invoice-status-{id}`, `invoice-detail-btn-{id}`, `invoice-download-btn-{id}`, `invoice-download-spinner-{id}`) y paginación (`pagination-info`, `pagination-prev-btn`, `pagination-next-btn`).
- **`frontend/src/App.tsx` / `frontend/src/main.tsx`**: `AppRoutes` y `App` (`/login`, `/invoices` protegida, `*` → `/invoices`).
- **`frontend/src/test/setup.ts` / `frontend/src/__tests__/portal.test.tsx`**: Setup Vitest (con polyfills de `Storage` para Node 26 y `URL.createObjectURL`) y 7 pruebas cubriendo todos los escenarios Gherkin y reglas BR-01 a BR-05.
- **Archivos preservados sin alterar:** `index.html`, `tests/conftest.py`, `tests/test_smoke.py`, `contracts/*`, `services/*`.

**Compilación y ejecución:**
```bash
cd frontend
npm run typecheck   # tsc --noEmit
npm test            # vitest run
npm run build       # tsc --noEmit && vite build
```

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` (si existe) y los artefactos en `./.agentscontext/MEGA-028-WEB-001/`. Ejecuta verificaciones reales en la tecnología adecuada (Playwright E2E y pruebas funcionales de interfaz) cubriendo:

1. **Pruebas Funcionales de Casos de Uso (`1_PO_SPEC.md` / Requerimiento Original):**
## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)  
```gherkin
Feature: Gestión de Autenticación, Consulta de Facturas y Descarga de Comprobantes
  Como usuario del portal web
  Quiero autenticarme, listar mis facturas y descargar comprobantes PDF de forma segura
  Para operar el sistema cumpliendo con los estándares de calidad y seguridad

  Scenario: Inicio de sesión exitoso y navegación a facturas (Happy Path)
    Given que el usuario se encuentra en la "LoginPage"
    When ingresa credenciales válidas y hace clic en "Iniciar Sesión"
    Then el sistema almacena el token Bearer en el "AuthContext"
    And redirige al usuario a la ruta protegida "/invoices"
    And muestra el listado de facturas asociadas a su cuenta

  Scenario: Intento de acceso a ruta protegida sin autenticación (Edge Case)
    Given que el usuario no ha iniciado sesión
    When intenta acceder directamente a la URL "/invoices" a través de la barra de direcciones
    Then el componente "ProtectedRoute" intercepta la navegación
    And redirige inmediatamente al usuario hacia la "LoginPage"

  Scenario: Manejo de error en la descarga de un comprobante PDF (Edge Case)
    Given que el usuario está autenticado en la "InvoicesPage"
    And visualiza el listado de facturas
    When hace clic en el botón "Descargar PDF" de una factura y el servidor responde con un error 500
    Then el botón de descarga revierte su estado de carga a normal
    And el sistema muestra un mensaje de error claro indicando que la descarga falló

  Scenario: Accesibilidad y navegación por teclado en la pantalla de Login (Requisito No Funcional)
    Given que el usuario accede a la "LoginPage" utilizando un lector de pantalla o teclado
    When presiona la tecla "Tab" secuencialmente para navegar por los elementos interactivos
    Then el foco del teclado se desplaza de forma lógica y visible por los campos de usuario, contraseña y el botón de "Iniciar Sesión"
    And todos los campos de entrada cuentan con etiquetas ARIA asociadas correctamente
```

2. **Pruebas de Paridad Visual y Diseño (`2A_UXUI_SPEC.md` y `UI_PROTOTYPE.html` / Directivas del Perfil):**
## 4. Tabla Obligatoria de Selectores `data-testid`  
| Selector `data-testid` | Elemento / Pantalla | Contrato / Flujo Gherkin Asociado |
| --- | --- | --- |
| `login-page` | Contenedor principal de `LoginPage` | Escenario Login / ProtectedRoute / Accesibilidad |
| `login-form` | Formulario de autenticación | `POST /api/auth/login` (`LoginRequest`) |
| `login-email-input` | Input de correo electrónico | `LoginRequest.email` + navegación `Tab` |
| `login-password-input` | Input de contraseña | `LoginRequest.password` + navegación `Tab` |
| `login-submit-btn` | Botón "Iniciar Sesión" | Submit login + estado Loading |
| `login-error-alert` | Alerta inline de error de login | `401 ErrorResponse` |
| `protected-redirect-notice` | Aviso al redirigir desde ruta privada sin sesión | Escenario `ProtectedRoute` (`/invoices` -> `/login`) |
| `portal-header` | Barra superior del portal autenticado | Navegación base (sin panel de soporte — BR-05) |
| `user-profile-badge` | Nombre, correo y rol del titular | `GET /api/auth/me` (`UserResponse`) |
| `theme-toggle-btn` | Interruptor Light/Dark Mode | Soporte Dark Mode |
| `logout-btn` | Botón "Cerrar Sesión" | Limpieza de `AuthContext` y redirección a `/login` |
| `invoices-page` | Contenedor principal de `InvoicesPage` | Ruta protegida `/invoices` |
| `filter-start-date` | Input fecha "Desde" (`start_date`) | BR-03 filtro rango de fechas |
| `filter-end-date` | Input fecha "Hasta" (`end_date`) | BR-03 filtro rango de fechas |
| `filter-status-select` | Selector de estado (`InvoiceStatus`) | BR-03 (`PAID`, `PENDING`, `OVERDUE`, `CANCELLED`) |
| `filter-apply-btn` | Botón "Aplicar filtros" | Ejecuta `GET /api/invoices` |
| `filter-reset-btn` | Botón "Limpiar" | Restablece filtros y página `1` |
| `filter-date-error` | Mensaje de error cuando `start_date > end_date` | Validación BR-03 |
| `invoices-loading-state` | Skeleton de carga de tabla | Estado Loading |
| `invoices-empty-state` | Estado vacío cuando `items.length === 0` | Estado Empty |
| `invoices-table` | Tabla de facturas del titular | `PaginatedInvoiceResponse.items` |
| `invoice-row-{id}` | Fila de factura individual | `InvoiceSummary.id` |
| `invoice-status-{id}` | Badge de estado de la factura | `InvoiceSummary.status` |
| `invoice-detail-btn-{id}` | Botón "Ver detalle" | `GET /api/invoices/{id}` (`InvoiceDetail`) |
| `invoice-download-btn-{id}` | Botón "Descargar PDF" por fila | `GET /api/invoices/{id}/receipt` (BR-04) |
| `invoice-download-spinner-{id}` | Indicador de carga dentro del botón PDF | Bloqueo visual durante descarga (BR-04) |
| `pagination-info` | Resumen de página y total de registros | `PaginationMeta` |
| `pagination-prev-btn` | Botón página anterior | `page - 1` |
| `pagination-next-btn` | Botón página siguiente | `page + 1` |
| `invoice-detail-modal` | Modal de detalle de factura | `InvoiceDetail` (`items`, `net_amount`, `tax_amount`) |
| `invoice-detail-items` | Tabla de líneas de detalle dentro del modal | `InvoiceLineItem[]` |
| `invoice-detail-download-btn` | Botón "Descargar PDF" dentro del modal | Descarga desde detalle |
| `invoice-detail-close-btn` | Botón cerrar modal | Accesibilidad / cierre |
| `toast-container` | Contenedor `aria-live="polite"` de toasts | Notificaciones no bloqueantes |
| `toast-error` | Toast de error (ej. HTTP 500 en descarga PDF) | Escenario Error 500 en descarga PDF |
| `toast-success` | Toast de confirmación de descarga PDF | Estado Success |

3. **Pruebas de Arquitectura, Fronteras y Anti-Stubs (`2B_IMPLEMENTATION_PLAN.md` / Directivas del Perfil):**
## 2. Contratos de Datos y Esquema de Estado  
### 2.1 Tipos TypeScript Derivados de Contratos OpenAPI (`frontend/src/types/contracts.ts`)  
Todos los tipos corresponden uno a uno con `auth_openapi.json` e `invoices_openapi.json` (sin inventar campos ni alterar estructuras del backend — BR-05):  
```ts
// === Derivados de auth_openapi.json ===
export type UserRole = 'cliente' | 'soporte';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: 'bearer';
  expires_in: number;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface ValidationErrorItem {
  loc: Array<string | number>;
  msg: string;
  type: string;
}

export interface HTTPValidationError {
  detail: ValidationErrorItem[];
}

// === Derivados de invoices_openapi.json ===
export type InvoiceStatus = 'PAID' | 'PENDING' | 'OVERDUE' | 'CANCELLED';

export interface InvoiceLineItem {
  description: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
}

export interface InvoiceSummary {
  id: string;
  invoice_number: string;
  owner_id: string;
  issue_date: string; // YYYY-MM-DD
  due_date: string;   // YYYY-MM-DD
  status: InvoiceStatus;
  currency: string;
  total_amount: string;
}

export interface InvoiceDetail extends InvoiceSummary {
  tax_amount: string;
  net_amount: string;
  payment_method: string | null;
  paid_at: string | null;
  items: InvoiceLineItem[];
}

export interface PaginationMeta {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedInvoiceResponse {
  items: InvoiceSummary[];
  pagination: PaginationMeta;
}

export interface InvoiceListQuery {
  page?: number;
  limit?: number;
  status?: InvoiceStatus | '';
  start_date?: string;
  end_date?: string;
}

// Error unificado compatible con auth_openapi.json e invoices_openapi.json
export interface ErrorResponse {
  detail: string;
  code: string;
  status_code?: number;
}

export interface ReceiptDownloadResult {
  blob: Blob;
  filename: string;
}

```

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
- **`services/MEGA-028-WEB-001/contracts/auth_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`).
- **`services/MEGA-028-WEB-001/contracts/invoices_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `092e1fb71b802978cf53af8dad4f54e732c592641010dbf2459ad26e3f404ae0`).

## 3B. HANDOFF Y CONTEXTO RAG ENSAMBLADO (`handoff.json` + BÓVEDA)
### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# MEGA-028-WEB-001 - Resumen Técnico de Desarrollo", "sections": [{"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "API_CONTRACTS", "chunk_indices": [1], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [6], "es_contrato_exacto": true}, {"seccion": "4. Archivos a Crear o Modificar en sandboxes/MEGA-028-WEB/", "chunk_count": 3, "section_key": "DATA_TESTIDS", "chunk_indices": [12, 19, 3], "es_contrato_exacto": true}, {"seccion": "Cumplimiento de Reglas de Negocio", "chunk_count": 4, "section_key": "BUSINESS_RULES", "chunk_indices": [4, 5, 2, 3], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [4], "es_contrato_exacto": true}, {"seccion": "1. Sistema de Diseño, Paleta y Tokens (Light & Dark Mode — WCAG 2.1 AA)", "chunk_count": 1, "section_key": "DESIGN_TOKENS", "chunk_indices": [0], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "DEV_TASK": {"v": 1, "author": "DEV_BRIDGE"}, "ARCH_PLAN": {"v": 1, "author": "HUMANO_MANUAL"}, "UXUI_SPEC": {"v": 1, "author": "HUMANO_MANUAL"}, "DEV_OUTPUT": {"v": 1, "author": "AGENTE_DESARROLLADOR"}, "UI_PROTOTYPE": {"v": 1, "author": "HUMANO_MANUAL"}}, "issue_key": "MEGA-028-WEB-001", "updated_at": "2026-12-23T01:59:56.827628+00:00", "initiative_id": 102, "schema_version": "2.0.0", "completed_stages": ["ARCH", "DEV", "PO", "UXUI"], "etapa_completada": "DEV"}
```

### SECCIONES CONTRACTUALES ADICIONALES
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** cliente autenticado del portal
**Quiero** acceder de forma segura a mi sesión, consultar mi listado de facturas filtrando por criterios específicos y descargar los comprobantes en PDF
**Para** gestionar eficientemente mi contabilidad y obtener los respaldos tributarios necesarios sin fricción.

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
- **BR-01**: El cliente API (`frontend/src/services/api.ts`) debe inyectar automáticamente el token de autenticación en formato Bearer en todas las cabeceras HTTP de solicitudes protegidas, basándose en los esquemas tipados de `auth_openapi.json` e `invoices_openapi.json`.
- **BR-02**: El acceso a rutas privadas (`frontend/src/components/ProtectedRoute.tsx`) está condicionado estrictamente a la validez de la sesión en el `AuthContext`. Si el token expira o no existe, el usuario debe ser redirigido automáticamente a la `LoginPage`.

- **BR-03**: La pantalla de consulta de facturas (`frontend/src/pages/InvoicesPage.tsx`) debe permitir filtrar los resultados simultáneamente por rango de fechas (desde/hasta) y estado de la factura, validando que la fecha "desde" no sea posterior a la fecha "hasta".
- **BR-04**: El botón de descarga de comprobante PDF debe bloquearse visualmente y mostrar un indicador de carga (spinner) durante el proceso de obtención del archivo, manejando errores de red mediante una notificación emergente sin bloquear la interfaz general.
- **BR-05**: Se prohíbe explícitamente desarrollar componentes o vistas relacionadas con el panel de soporte, así como alterar las estructuras de datos definidas en los contratos OpenAPI del backend.

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Inicio de sesión exitoso y navegación a facturas (Happy Path) | `login-page`, `login-form`, `login-email-input`, `login-password-input`, `login-submit-btn`, `portal-header`, `user-profile-badge`, `invoices-page`, `invoices-table`, `invoice-row-{id}` | Usuario ingresa credenciales válidas y envía `login-form` (`handleSubmit` -> `AuthContext.login` -> `api.postLogin` + `api.getCurrentUser`) | `AuthContext` guarda `access_token` y perfil; navega a `/invoices`; `InvoicesPage` ejecuta `api.getInvoices({ page: 1, limit: 10 })` con header `Authorization: Bearer ...` y renderiza el listado |
| Intento de acceso a ruta protegida sin autenticación (Edge Case) | `protected-redirect-notice`, `login-page`, `login-form` | Usuario sin sesión navega directamente a `/invoices` (`ProtectedRoute` evalúa `isAuthenticated === false`) | `ProtectedRoute` intercepta y retorna `<Navigate '/invoices' redirectedFrom: replace state="{{" to="/login" }}/>`; `LoginPage` se renderiza y muestra `protected-redirect-notice` |
| Manejo de error en la descarga de un comprobante PDF (Edge Case) | `invoices-page`, `invoice-download-btn-{id}`, `invoice-download-spinner-{id}`, `toast-container`, `toast-error` | Usuario hace clic en `invoice-download-btn-{id}` (`handleDownloadReceipt(id)` -> `api.downloadInvoiceReceipt(id)`) y el servidor responde HTTP `500` | Durante la petición el botón queda `disabled` mostrando `invoice-download-spinner-{id}`; al fallar `finally` limpia `downloadingIds`, el botón revierte a estado normal y se muestra `toast-error` con mensaje claro sin bloquear la UI |
| Accesibilidad y navegación por teclado en la pantalla de Login (Requisito No Funcional) | `login-page`, `login-email-input`, `login-password-input`, `login-submit-btn`, `login-error-alert` | Usuario navega secuencialmente con tecla `Tab` en `LoginPage` y lectores de pantalla inspeccionan atributos ARIA | El foco avanza en orden lógico y visible (`login-email-input` -> `login-password-input` -> `login-submit-btn`); todos los inputs tienen `<label htmlFor>`, `aria-required="true"`, `aria-invalid` y `aria-describedby` vinculados |
| Filtrado simultáneo por fechas y estado + detalle de factura (BR-03, BR-04) | `filter-start-date`, `filter-end-date`, `filter-status-select`, `filter-apply-btn`, `filter-reset-btn`, `filter-date-error`, `invoices-loading-state`, `invoices-empty-state`, `invoice-detail-btn-{id}`, `invoice-detail-modal`, `invoice-detail-items`, `invoice-detail-download-btn`, `invoice-detail-close-btn`, `pagination-info`, `pagination-prev-btn`, `pagination-next-btn`, `toast-success` | Usuario aplica filtros (`handleApplyFilters`) o consulta detalle (`handleOpenDetail(id)`) | Si `start_date > end_date` muestra `filter-date-error` sin llamar API; si es válido consulta `GET /api/invoices` con todos los filtros y página `1`; al abrir detalle invoca `GET /api/invoices/{id}` y muestra modal accesible con `items`, neto, impuesto, total y botón de descarga PDF |

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`frontend/src/services/api.ts`** *(Crear)*: Cliente HTTP tipado basado en `fetch` con inyección automática de `Authorization: Bearer`, refresh transparente ante `401`, clase `ApiError` y descarga binaria de PDF con lectura de `Content-Disposition`.
* **`frontend/src/context/AuthContext.tsx`** *(Crear)*: Proveedor React de autenticación (`AuthProvider` y hook `useAuth`), persistencia en `sessionStorage`, verificación de expiración, conexión con `api.ts` y soporte de `logout`.
* **`frontend/src/components/ProtectedRoute.tsx`** *(Crear)*: Componente guard de rutas privadas que verifica sesión válida en `AuthContext`, renderiza estado de verificación inicial mientras hidrata y redirige a `/login` preservando `redirectedFrom`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:DEV:GENERAL" sensitivity="INTERNAL">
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
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* Ejecutar `npm install` dentro de `sandboxes/MEGA-028-WEB/frontend/` y verificar disponibilidad de `tsc`, `vite` y `vitest`.  
3. **Crear los tipos estrictos desde OpenAPI (`frontend/src/types/contracts.ts`):**
* Declarar exactamente las interfaces y uniones de la Sección 2.1 (`UserRole`, `LoginRequest`, `RefreshTokenRequest`, `TokenResponse`, `UserResponse`, `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse`, `InvoiceListQuery`, `ErrorResponse`, `HTTPValidationError`, `ReceiptDownloadResult`).  
4. **Implementar el cliente API con inyección Bearer (`frontend/src/services/api.ts`):**
* Implementar la clase `ApiError`, el registro de callbacks `configureAuthHandlers` y la función base `requestJson<T>(path, options)` que:
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
5. **Implementar `frontend/src/context/AuthContext.tsx`:**
* Gestionar estado `{ accessToken, refreshToken, expiresAt, user, isInitializing }`, sincronizando tokens en `sessionStorage`.
* Registrar los callbacks en `configureAuthHandlers` al montar el proveedor.
* En la inicialización (`useEffect`), si existe sesión guardada y no ha expirado, llamar a `getCurrentUser()`; si falla o venció, ejecutar `logout('expired')`.
* Exponer `login`, `logout`, `user`, `accessToken`, `isAuthenticated` e `isInitializing` mediante `useAuth()`.  
6. **Implementar `frontend/src/components/ProtectedRoute.tsx`:**
* Consumir `useAuth()`.
* Mientras `isInitializing` sea `true`, mostrar un contenedor accesible con `role="status"` ("Verificando sesión...").
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
### 2.3 Arquitectura del Cliente API (`frontend/src/services/api.ts`)  
| Capacidad | Especificación Técnica |
| --- | --- |
| **Configuración Base** | `API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''` (compatible con rutas relativas `/` definidas en `servers` de `auth_openapi.json` y proxy de Vite en desarrollo). |
| **Inyección Bearer Automática (BR-01)** | `api.ts` expone `configureAuthHandlers({ getAccessToken, getRefreshToken, onTokensRefreshed, onUnauthorized })`. Toda llamada marcada con `requiresAuth: true` adjunta `Authorization: Bearer ${token}` automáticamente. |
| **Renovación Transparente y Manejo `401`** | Si una petición protegida recibe `401` y existe `refreshToken`, ejecuta una sola promesa compartida (`refreshInFlight`) contra `POST /api/auth/refresh`. Si logra renovar, reintenta la petición original una vez; si falla o no hay refresh token, invoca `onUnauthorized()` para cerrar sesión y redirigir a `/login`. |
| **Clase `ApiError`** | Extiende `Error` con `{ status: number; code: string; detail: string; raw?: unknown }`. Parsea tanto `ErrorResponse` como `HTTPValidationError` y fallos de red/500 con mensajes claros en español. |
| **Descarga Binaria PDF (`downloadInvoiceReceipt`)** | Realiza `GET /api/invoices/${encodeURIComponent(id)}/receipt` con `Accept: application/pdf` y `Authorization: Bearer ...`. Valida `response.ok` (si recibe `500`, `403`, `404` o error de red lanza `ApiError`), extrae el nombre desde `Content-Disposition` con fallback `factura_${id}.pdf` y retorna `{ blob, filename }`. |
| **Endpoints Soportados (Estrictos)** | `postLogin`, `postRefreshToken`, `getCurrentUser`, `getInvoices`, `getInvoiceDetail`, `downloadInvoiceReceipt`. Prohibido añadir endpoints de soporte (BR-05). |
</untrusted_reference_doc>

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Ejecuta las pruebas reales en la terminal/navegador del IDE** (ej: `npx playwright test / pytest ./tests/ -v`) y captura la salida real (`stdout`, `stderr` y `exit_code`).
2. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados.
3. **Genera `.agentscontext/MEGA-028-WEB-001/4_QA_REPORT.json`** respetando EXACTAMENTE las 5 claves raíz obligatorias (`overall_status`, `test_execution`, `dod_audit`, `coderabbit_review`, `remediation_instructions`) con `total_tests` numérico y `dod_audit` como objeto con `po`, `uxui`, `arch`:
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
  python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-WEB-001
  ```

   - **Opción Rama Git (`GIT_BRANCH`):**
  Asegura que `.agentscontext/MEGA-028-WEB-001/4_QA_REPORT.json` esté guardado y ejecuta:
  ```bash
  git add .
  git commit -m "test(MEGA-028-WEB-001): submit qa report"
  git push origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma)*

   - **Opción Registro en Estudio Web (`MANUAL_ZIP` / UI):**
  Copia o sube `.agentscontext/MEGA-028-WEB-001/4_QA_REPORT.json` en la pestaña de Auditoría QA de la aplicación web.

   *(Retrocompatibilidad terminal local: `python orchestrator.py --register-qa MEGA-028-WEB-001`)*