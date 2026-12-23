# MEGA-028-WEB-001 Plan de Implementación de Arquitectura

## 1. Diagrama de Secuencia (Mermaid.js)

```mermaid
sequenceDiagram
    participant Usuario as Usuario (Navegador)
    participant Guard as ProtectedRoute
    participant AuthCtx as AuthContext
    participant Login as LoginPage
    participant Invoices as InvoicesPage
    participant Api as ApiClient (api.ts)
    participant Backend as Backend API (Auth e Invoices)

    %% Flujo 1: Acceso directo a ruta privada sin sesion
    Note over Usuario,Backend: Flujo 1 - Proteccion de Ruta Privada (/invoices sin sesion)
    Usuario->>Guard: Navega a /invoices
    activate Guard
    Guard->>AuthCtx: Lee isAuthenticated y isInitializing
    activate AuthCtx
    AuthCtx-->>Guard: isAuthenticated = false
    deactivate AuthCtx
    Guard-->>Login: Navigate to /login { state: { redirectedFrom: '/invoices' } }
    deactivate Guard
    activate Login
    Login-->>Usuario: Renderiza login-page y muestra protected-redirect-notice
    deactivate Login

    %% Flujo 2: Autenticacion exitosa y redireccion a facturas
    Note over Usuario,Backend: Flujo 2 - Inicio de Sesion y Carga Inicial de Facturas
    Usuario->>Login: Completa login-email-input, login-password-input y pulsa login-submit-btn
    activate Login
    Login->>AuthCtx: login({ email, password })
    activate AuthCtx
    AuthCtx->>Api: postLogin({ email, password })
    activate Api
    Api->>Backend: POST /api/auth/login { email, password }
    activate Backend
    Backend-->>Api: Respuesta HTTP (200 TokenResponse o 401 ErrorResponse)
    deactivate Backend
    Api-->>AuthCtx: Resultado de login
    deactivate Api
    deactivate AuthCtx
    deactivate Login

    alt Credenciales validas (200 OK)
        activate AuthCtx
        AuthCtx->>AuthCtx: Almacena access_token, refresh_token y expiresAt
        AuthCtx->>Api: getCurrentUser() [Authorization: Bearer access_token]
        activate Api
        Api->>Backend: GET /api/auth/me
        activate Backend
        Backend-->>Api: 200 OK UserResponse
        deactivate Backend
        Api-->>AuthCtx: UserResponse
        deactivate Api
        AuthCtx-->>Login: Sesion activa establecida
        deactivate AuthCtx
        activate Login
        Login-->>Invoices: navigate('/invoices', { replace: true })
        deactivate Login
        activate Invoices
        Invoices->>Api: getInvoices({ page: 1, limit: 10 })
        activate Api
        Api->>Backend: GET /api/invoices?page=1&limit=10 [Authorization: Bearer access_token]
        activate Backend
        Backend-->>Api: 200 OK PaginatedInvoiceResponse
        deactivate Backend
        Api-->>Invoices: PaginatedInvoiceResponse
        deactivate Api
        Invoices-->>Usuario: Renderiza invoices-table y pagination-info
        deactivate Invoices
    else Credenciales invalidas (401 Unauthorized)
        activate Login
        Login-->>Usuario: Muestra login-error-alert y mantiene foco en formulario
        deactivate Login
    end

    %% Flujo 3: Filtrado simultaneo por fechas y estado
    Note over Usuario,Backend: Flujo 3 - Filtrado de Facturas (Fechas y Estado)
    Usuario->>Invoices: Selecciona filter-start-date, filter-end-date, filter-status-select y pulsa filter-apply-btn
    activate Invoices
    Invoices->>Invoices: Valida start_date menor o igual a end_date
    deactivate Invoices

    alt Rango de fechas valido
        activate Invoices
        Invoices->>Api: getInvoices({ page: 1, limit: 10, status, start_date, end_date })
        activate Api
        Api->>Backend: GET /api/invoices?page=1&limit=10&status=...&start_date=...&end_date=...
        activate Backend
        Backend-->>Api: 200 OK PaginatedInvoiceResponse
        deactivate Backend
        Api-->>Invoices: PaginatedInvoiceResponse
        deactivate Api
        Invoices-->>Usuario: Actualiza invoices-table o muestra invoices-empty-state
        deactivate Invoices
    else Rango de fechas invalido (start_date mayor que end_date)
        activate Invoices
        Invoices-->>Usuario: Muestra filter-date-error sin invocar API
        deactivate Invoices
    end

    %% Flujo 4: Descarga de comprobante PDF con manejo de carga y error 500
    Note over Usuario,Backend: Flujo 4 - Descarga de Comprobante PDF (GET /api/invoices/{id}/receipt)
    Usuario->>Invoices: Pulsa invoice-download-btn-{id}
    activate Invoices
    Invoices->>Invoices: Agrega id a downloadingIds (boton disabled + invoice-download-spinner-{id})
    Invoices->>Api: downloadInvoiceReceipt(id)
    activate Api
    Api->>Backend: GET /api/invoices/{id}/receipt [Authorization: Bearer access_token]
    activate Backend
    Backend-->>Api: Respuesta HTTP (200 application/pdf o 500/401/403/404)
    deactivate Backend
    Api-->>Invoices: Resultado de descarga (Blob y filename o ApiError)
    deactivate Api
    deactivate Invoices

    alt Descarga exitosa (200 application/pdf)
        activate Invoices
        Invoices->>Invoices: Quita id de downloadingIds, dispara descarga de factura_{id}.pdf
        Invoices-->>Usuario: Boton vuelve a estado normal y muestra toast-success
        deactivate Invoices
    else Error de servidor o red (ej. HTTP 500)
        activate Invoices
        Invoices->>Invoices: Quita id de downloadingIds (revierte boton a normal)
        Invoices-->>Usuario: Muestra toast-error sin bloquear el resto de la UI
        deactivate Invoices
    else Token expirado (401 tras fallo de refresh)
        activate AuthCtx
        AuthCtx->>AuthCtx: Ejecuta logout() y limpia sesion
        AuthCtx-->>Login: Redirige a /login con protected-redirect-notice
        deactivate AuthCtx
    end

```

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

### 2.2 Esquema de Estado de Sesión (`frontend/src/context/AuthContext.tsx`)

| Propiedad / Método | Tipo | Comportamiento y Regla |
| --- | --- | --- |
| `accessToken` | `string | null` | Almacenado en memoria y sincronizado con `sessionStorage` (`portal_auth_session`). Inyectado automáticamente en `api.ts` como `Authorization: Bearer {accessToken}` (BR-01). |
| `refreshToken` | `string | null` | Usado por el interceptor de `api.ts` ante un `401` en rutas protegidas para intentar una única renovación vía `POST /api/auth/refresh`. |
| `expiresAt` | `number | null` | Marca temporal en milisegundos (`Date.now() + expires_in * 1000`). Si `Date.now() >= expiresAt`, la sesión se considera vencida (BR-02). |
| `user` | `UserResponse | null` | Obtenido mediante `GET /api/auth/me` tras `login` o hidratación inicial de sesión. |
| `isAuthenticated` | `boolean` | `Boolean(accessToken && user && (!expiresAt |
| `isInitializing` | `boolean` | `true` durante la verificación inicial de sesión guardada (`GET /api/auth/me`), evitando parpadeos prematuros en `ProtectedRoute`. |
| `login(credentials)` | `(req: LoginRequest) => Promise<UserResponse>` | Ejecuta `POST /api/auth/login`, guarda tokens, consulta `GET /api/auth/me` y actualiza el contexto. |
| `logout(reason?)` | `(reason?: 'manual' | 'expired') => void` | Limpia memoria, `sessionStorage` y callbacks de sesión; si `reason === 'expired'`, gatilla redirección automática a `/login` con aviso de sesión expirada (BR-02). |

### 2.3 Arquitectura del Cliente API (`frontend/src/services/api.ts`)

| Capacidad | Especificación Técnica |
| --- | --- |
| **Configuración Base** | `API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''` (compatible con rutas relativas `/` definidas en `servers` de `auth_openapi.json` y proxy de Vite en desarrollo). |
| **Inyección Bearer Automática (BR-01)** | `api.ts` expone `configureAuthHandlers({ getAccessToken, getRefreshToken, onTokensRefreshed, onUnauthorized })`. Toda llamada marcada con `requiresAuth: true` adjunta `Authorization: Bearer ${token}` automáticamente. |
| **Renovación Transparente y Manejo `401`** | Si una petición protegida recibe `401` y existe `refreshToken`, ejecuta una sola promesa compartida (`refreshInFlight`) contra `POST /api/auth/refresh`. Si logra renovar, reintenta la petición original una vez; si falla o no hay refresh token, invoca `onUnauthorized()` para cerrar sesión y redirigir a `/login`. |
| **Clase `ApiError`** | Extiende `Error` con `{ status: number; code: string; detail: string; raw?: unknown }`. Parsea tanto `ErrorResponse` como `HTTPValidationError` y fallos de red/500 con mensajes claros en español. |
| **Descarga Binaria PDF (`downloadInvoiceReceipt`)** | Realiza `GET /api/invoices/${encodeURIComponent(id)}/receipt` con `Accept: application/pdf` y `Authorization: Bearer ...`. Valida `response.ok` (si recibe `500`, `403`, `404` o error de red lanza `ApiError`), extrae el nombre desde `Content-Disposition` con fallback `factura_${id}.pdf` y retorna `{ blob, filename }`. |
| **Endpoints Soportados (Estrictos)** | `postLogin`, `postRefreshToken`, `getCurrentUser`, `getInvoices`, `getInvoiceDetail`, `downloadInvoiceReceipt`. Prohibido añadir endpoints de soporte (BR-05). |

### 2.4 Esquema de Estado Local en `InvoicesPage.tsx` y Notificaciones (`ToastContext` / estado local)

* **Filtros activos y borrador:** `draftFilters` (`start_date`, `end_date`, `status`), `appliedFilters`, `dateRangeError: string | null` (valida `start_date <= end_date` antes de disparar `GET /api/invoices` — BR-03).
* **Paginación:** `page` (inicial `1`), `limit` (default `10`), `pagination: PaginationMeta`.
* **Listado y estados visuales:** `invoices: InvoiceSummary[]`, `isLoadingList: boolean`, `listError: string | null`.
* **Descarga concurrente por fila (BR-04):** `downloadingIds: Set<string>` (permite deshabilitar únicamente el botón `invoice-download-btn-{id}` en curso con su spinner `invoice-download-spinner-{id}`, sin bloquear el resto de la tabla ni otros botones).
* **Modal de detalle:** `selectedInvoice: InvoiceDetail | null`, `isLoadingDetail: boolean`.
* **Toasts no bloqueantes:** `toasts: Array<{ id: string; type: 'success' | 'error'; message: string }>` renderizados en `toast-container` con `aria-live="polite"`.
* **Tema Light/Dark:** `theme: 'light' | 'dark'` sincronizado con la clase `dark` en `document.documentElement` y `localStorage`.

## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)

| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Inicio de sesión exitoso y navegación a facturas (Happy Path) | `login-page`, `login-form`, `login-email-input`, `login-password-input`, `login-submit-btn`, `portal-header`, `user-profile-badge`, `invoices-page`, `invoices-table`, `invoice-row-{id}` | Usuario ingresa credenciales válidas y envía `login-form` (`handleSubmit` -> `AuthContext.login` -> `api.postLogin` + `api.getCurrentUser`) | `AuthContext` guarda `access_token` y perfil; navega a `/invoices`; `InvoicesPage` ejecuta `api.getInvoices({ page: 1, limit: 10 })` con header `Authorization: Bearer ...` y renderiza el listado |
| Intento de acceso a ruta protegida sin autenticación (Edge Case) | `protected-redirect-notice`, `login-page`, `login-form` | Usuario sin sesión navega directamente a `/invoices` (`ProtectedRoute` evalúa `isAuthenticated === false`) | `ProtectedRoute` intercepta y retorna `<Navigate '/invoices' redirectedFrom: replace state="{{" to="/login" }}/>`; `LoginPage` se renderiza y muestra `protected-redirect-notice` |
| Manejo de error en la descarga de un comprobante PDF (Edge Case) | `invoices-page`, `invoice-download-btn-{id}`, `invoice-download-spinner-{id}`, `toast-container`, `toast-error` | Usuario hace clic en `invoice-download-btn-{id}` (`handleDownloadReceipt(id)` -> `api.downloadInvoiceReceipt(id)`) y el servidor responde HTTP `500` | Durante la petición el botón queda `disabled` mostrando `invoice-download-spinner-{id}`; al fallar `finally` limpia `downloadingIds`, el botón revierte a estado normal y se muestra `toast-error` con mensaje claro sin bloquear la UI |
| Accesibilidad y navegación por teclado en la pantalla de Login (Requisito No Funcional) | `login-page`, `login-email-input`, `login-password-input`, `login-submit-btn`, `login-error-alert` | Usuario navega secuencialmente con tecla `Tab` en `LoginPage` y lectores de pantalla inspeccionan atributos ARIA | El foco avanza en orden lógico y visible (`login-email-input` -> `login-password-input` -> `login-submit-btn`); todos los inputs tienen `<label htmlFor>`, `aria-required="true"`, `aria-invalid` y `aria-describedby` vinculados |
| Filtrado simultáneo por fechas y estado + detalle de factura (BR-03, BR-04) | `filter-start-date`, `filter-end-date`, `filter-status-select`, `filter-apply-btn`, `filter-reset-btn`, `filter-date-error`, `invoices-loading-state`, `invoices-empty-state`, `invoice-detail-btn-{id}`, `invoice-detail-modal`, `invoice-detail-items`, `invoice-detail-download-btn`, `invoice-detail-close-btn`, `pagination-info`, `pagination-prev-btn`, `pagination-next-btn`, `toast-success` | Usuario aplica filtros (`handleApplyFilters`) o consulta detalle (`handleOpenDetail(id)`) | Si `start_date > end_date` muestra `filter-date-error` sin llamar API; si es válido consulta `GET /api/invoices` con todos los filtros y página `1`; al abrir detalle invoca `GET /api/invoices/{id}` y muestra modal accesible con `items`, neto, impuesto, total y botón de descarga PDF |

## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-WEB/

* **`frontend/package.json`** *(Crear)*: Dependencias de producción (`react`, `react-dom`, `react-router-dom`) y desarrollo (`typescript`, `vite`, `@vitejs/plugin-react`, `tailwindcss`, `@tailwindcss/postcss` o `postcss` + `autoprefixer`, `vitest`, `jsdom`, `@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`). Scripts `dev`, `build`, `preview`, `test` y `typecheck`.
* **`frontend/tsconfig.json`** *(Crear)*: Configuración estricta de TypeScript (`strict: true`, `jsx: "react-jsx"`, `moduleResolution: "bundler"`, `noUnusedLocals: true`).
* **`frontend/vite.config.ts`** *(Crear)*: Configuración de Vite con plugin React, proxy de desarrollo `/api` hacia `http://localhost:8000` y configuración de `vitest` (`environment: "jsdom"`, `setupFiles: "./src/test/setup.ts"`).
* **`frontend/index.html`** *(Crear)*: Documento HTML raíz de la SPA React+Vite con `<div id="root"></div>` y carga de `/src/main.tsx`.
* **`frontend/src/index.css`** *(Crear)*: Directivas Tailwind CSS y variables CSS de Light/Dark Mode definidas en `2A_UXUI_SPEC.md` (`--bg-canvas`, `--bg-surface`, `--border-subtle`, `--text-primary`, `--text-secondary`), estilos de foco visible WCAG 2.1 AA y animación de spinner.
* **`frontend/src/types/contracts.ts`** *(Crear)*: Interfaces y tipos TypeScript estrictos derivados de `auth_openapi.json` e `invoices_openapi.json`.
* **`frontend/src/services/api.ts`** *(Crear)*: Cliente HTTP tipado basado en `fetch` con inyección automática de `Authorization: Bearer`, refresh transparente ante `401`, clase `ApiError` y descarga binaria de PDF con lectura de `Content-Disposition`.
* **`frontend/src/context/AuthContext.tsx`** *(Crear)*: Proveedor React de autenticación (`AuthProvider` y hook `useAuth`), persistencia en `sessionStorage`, verificación de expiración, conexión con `api.ts` y soporte de `logout`.
* **`frontend/src/components/ProtectedRoute.tsx`** *(Crear)*: Componente guard de rutas privadas que verifica sesión válida en `AuthContext`, renderiza estado de verificación inicial mientras hidrata y redirige a `/login` preservando `redirectedFrom`.
* **`frontend/src/components/PortalHeader.tsx`** *(Crear)*: Barra superior autenticada (`portal-header`) con insignia de perfil (`user-profile-badge`), interruptor Light/Dark Mode (`theme-toggle-btn`) y cierre de sesión (`logout-btn`), sin ningún enlace ni referencia a soporte (BR-05).
* **`frontend/src/components/InvoiceDetailModal.tsx`** *(Crear)*: Modal accesible (`role="dialog"`, `aria-modal="true"`, cierre por `Escape` y botón `invoice-detail-close-btn`) mostrando `InvoiceDetail`, `invoice-detail-items` y botón `invoice-detail-download-btn`.
* **`frontend/src/components/ToastContainer.tsx`** *(Crear)*: Contenedor no bloqueante (`toast-container`, `aria-live="polite"`) que renderiza alertas `toast-error` y `toast-success`.
* **`frontend/src/pages/LoginPage.tsx`** *(Crear)*: Pantalla de autenticación accesible por teclado y lector de pantalla con manejo de estados Idle/Loading/Error y aviso `protected-redirect-notice`.
* **`frontend/src/pages/InvoicesPage.tsx`** *(Crear)*: Pantalla protegida de consulta de facturas con filtros simultáneos (`start_date`, `end_date`, `status`), validación de rango de fechas, tabla paginada, skeleton de carga, estado vacío, modal de detalle y descarga PDF por fila con estado de carga individual y manejo de errores.
* **`frontend/src/App.tsx`** *(Crear)*: Definición de rutas con `BrowserRouter` / `AppRoutes` (`/login`, `/invoices` envuelta en `<ProtectedRoute>`, redirección por defecto `*` -> `/invoices`) y montaje de `AuthProvider`.
* **`frontend/src/main.tsx`** *(Crear)*: Punto de entrada React (`createRoot`) montando `<App/>`.
* **`frontend/src/test/setup.ts`** *(Crear)*: Configuración de `@testing-library/jest-dom/vitest` y polyfills necesarios (`URL.createObjectURL`, `URL.revokeObjectURL`).
* **`frontend/src/__tests__/portal.test.tsx`** *(Crear)*: Suite automatizada con Vitest + React Testing Library cubriendo todos los escenarios Gherkin, reglas BR-01 a BR-05 y todos los selectores `data-testid` obligatorios.
* **`tests/test_smoke.py`** *(Revisar / Mantener)*: Confirmar que las pruebas smoke existentes del workspace siguen pasando sin regresiones y que los archivos de `contracts/` no han sido modificados.

## 5. Plan de Construcción Paso a Paso para el Agente Desarrollador

1. **Inspeccionar el workspace existente sin alterar contratos ni smoke tests:**
* Revisar `index.html`, `tests/conftest.py`, `tests/test_smoke.py` y los contratos en `services/MEGA-028-WEB-001/contracts/auth_openapi.json` e `invoices_openapi.json` dentro de `sandboxes/MEGA-028-WEB/`.
* Confirmar que ningún archivo en `contracts/` o `services/` será modificado (BR-05).


2. **Inicializar el proyecto React + TypeScript + Vite en `frontend/`:**
* Crear `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/index.html` y `frontend/src/index.css` (incluyendo los tokens CSS Light/Dark de `2A_UXUI_SPEC.md` y estilos Tailwind).
* Ejecutar `npm install` dentro de `sandboxes/MEGA-028-WEB/frontend/` y verificar disponibilidad de `tsc`, `vite` y `vitest`.


3. **Crear los tipos estrictos desde OpenAPI (`frontend/src/types/contracts.ts`):**
* Declarar exactamente las interfaces y uniones de la Sección 2.1 (`UserRole`, `LoginRequest`, `RefreshTokenRequest`, `TokenResponse`, `UserResponse`, `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse`, `InvoiceListQuery`, `ErrorResponse`, `HTTPValidationError`, `ReceiptDownloadResult`).


4. **Implementar el cliente API con inyección Bearer (`frontend/src/services/api.ts`):**
* Implementar la clase `ApiError`, el registro de callbacks `configureAuthHandlers` y la función base `requestJson<T>(path, options)` que:
* Inyecte `Authorization: Bearer ${token}` cuando `requiresAuth` sea `true`.
* Ante HTTP `401` en rutas protegidas, intente una única renovación vía `POST /api/auth/refresh` (con deduplicación `refreshInFlight`); si falla, dispare `onUnauthorized()`.
* Parsee errores `ErrorResponse` y `HTTPValidationError` en instancias `ApiError`.


* Implementar `postLogin`, `postRefreshToken`, `getCurrentUser`, `getInvoices` (construyendo `URLSearchParams` solo con parámetros presentes), `getInvoiceDetail` y `downloadInvoiceReceipt` (retornando `{ blob, filename }` y extrayendo `filename` de `Content-Disposition` con fallback `factura_${id}.pdf`).


5. **Implementar `frontend/src/context/AuthContext.tsx`:**
* Gestionar estado `{ accessToken, refreshToken, expiresAt, user, isInitializing }`, sincronizando tokens en `sessionStorage`.
* Registrar los callbacks en `configureAuthHandlers` al montar el proveedor.
* En la inicialización (`useEffect`), si existe sesión guardada y no ha expirado, llamar a `getCurrentUser()`; si falla o venció, ejecutar `logout('expired')`.
* Exponer `login`, `logout`, `user`, `accessToken`, `isAuthenticated` e `isInitializing` mediante `useAuth()`.


6. **Implementar `frontend/src/components/ProtectedRoute.tsx`:**
* Consumir `useAuth()`.
* Mientras `isInitializing` sea `true`, mostrar un contenedor accesible con `role="status"` ("Verificando sesión...").
* Si `!isAuthenticated`, retornar `<Navigate location.pathname redirectedFrom: replace state="{{" to="/login" }}/>`.
* Si está autenticado, renderizar `<Outlet/>` (o `children`).


7. **Implementar componentes auxiliares de UI (`PortalHeader.tsx`, `ToastContainer.tsx`, `InvoiceDetailModal.tsx`):**
* `PortalHeader.tsx`: incluir `data-testid="portal-header"`, `data-testid="user-profile-badge"` (`full_name`, `email`, `role`), `data-testid="theme-toggle-btn"` (alterna clase `dark` en `<html>`) y `data-testid="logout-btn"`. No incluir enlaces ni menciones al panel de soporte.
* `ToastContainer.tsx`: incluir `data-testid="toast-container"` con `aria-live="polite"` y elementos con `data-testid="toast-error"` (`role="alert"`) o `data-testid="toast-success"` (`role="status"`).
* `InvoiceDetailModal.tsx`: incluir `data-testid="invoice-detail-modal"`, `role="dialog"`, `aria-modal="true"`, cierre con tecla `Escape`, tabla `data-testid="invoice-detail-items"`, desglose neto/impuesto/total, `data-testid="invoice-detail-download-btn"` y `data-testid="invoice-detail-close-btn"`.


8. **Implementar `frontend/src/pages/LoginPage.tsx`:**
* Renderizar `data-testid="login-page"` y `data-testid="login-form"` con `noValidate`.
* Mostrar `data-testid="protected-redirect-notice"` cuando `location.state?.redirectedFrom` exista o la sesión haya expirado.
* Vincular `<label htmlFor>` a `data-testid="login-email-input"` (`type="email"`, `required`, `aria-required="true"`) y `data-testid="login-password-input"` (`type="password"`, `required`, `aria-required="true"`), seguidos en orden de tabulación por `data-testid="login-submit-btn"`.
* En submit, deshabilitar `login-submit-btn` mostrando spinner + "Validando...", invocar `login({ email, password })` y redirigir a `redirectedFrom || '/invoices'` con `{ replace: true }`. En error `401`/red, mostrar `data-testid="login-error-alert"` (`role="alert"`, `aria-live="assertive"`) y marcar `aria-invalid="true"`.


9. **Implementar `frontend/src/pages/InvoicesPage.tsx`:**
* Componer `PortalHeader`, barra de filtros (`filter-start-date`, `filter-end-date`, `filter-status-select`, `filter-apply-btn`, `filter-reset-btn`, `filter-date-error`), estados de tabla (`invoices-loading-state`, `invoices-empty-state`, `invoices-table`, `invoice-row-{id}`, `invoice-status-{id}`, `invoice-detail-btn-{id}`, `invoice-download-btn-{id}`, `invoice-download-spinner-{id}`), controles de paginación (`pagination-info`, `pagination-prev-btn`, `pagination-next-btn`), `InvoiceDetailModal` y `ToastContainer`.
* En `handleApplyFilters`: validar que si `start_date` y `end_date` están definidos y `start_date > end_date`, se muestre `filter-date-error` y no se llame al backend; en caso válido, reiniciar a `page = 1` y consultar `getInvoices`.
* En `handleDownloadReceipt(id)`: añadir `id` a `downloadingIds`, invocar `downloadInvoiceReceipt(id)`, crear enlace temporal con `URL.createObjectURL(blob)` para descargar `filename` y emitir `toast-success`. En `catch` (ej. HTTP `500` o error de red), emitir `toast-error` con mensaje claro; en `finally`, eliminar `id` de `downloadingIds` para revertir siempre el botón a estado normal.
* En `handleOpenDetail(id)`: invocar `getInvoiceDetail(id)` y abrir `InvoiceDetailModal`; ante `403`/`404` mostrar `toast-error`.


10. **Conectar rutas en `frontend/src/App.tsx` y `frontend/src/main.tsx`:**
* Exportar `AppRoutes` (para reutilizar en tests con `MemoryRouter`) y `App` envuelto en `BrowserRouter` + `AuthProvider`.
* Configurar rutas: `/login` -> `<LoginPage/>`, `<Route element={<ProtectedRoute/>}>` conteniendo `/invoices` -> `<InvoicesPage/>`, y `*` -> `<Navigate replace to="/invoices"/>`.


11. **Implementar pruebas automatizadas y verificación final:**
* Crear `frontend/src/test/setup.ts` y `frontend/src/__tests__/portal.test.tsx` verificando con `fetch` mockeado:
* Acceso directo a `/invoices` sin sesión redirige a `/login` y muestra `protected-redirect-notice`.
* Login exitoso guarda token Bearer en `AuthContext`, envía `Authorization: Bearer ...` a `/api/auth/me` y `/api/invoices`, redirige a `/invoices` y renderiza `invoices-table`.
* Login con credenciales inválidas (`401`) muestra `login-error-alert`.
* Navegación secuencial con `userEvent.tab()` en `LoginPage` recorre `login-email-input` -> `login-password-input` -> `login-submit-btn` y valida atributos ARIA (`aria-required`, `<label>`).
* Validación de rango de fechas (`start_date > end_date` muestra `filter-date-error`) y filtrado simultáneo (`start_date`, `end_date`, `status`).
* Descarga PDF exitosa (deshabilita botón con `invoice-download-spinner-{id}`, dispara descarga y muestra `toast-success`) y descarga PDF con error HTTP `500` (revierte botón a habilitado, oculta spinner y muestra `toast-error` sin bloquear otros botones).
* Apertura y cierre de `invoice-detail-modal` con `invoice-detail-items`.


* Ejecutar en `sandboxes/MEGA-028-WEB/frontend/`: `npm run typecheck`, `npm test -- --run` y `npm run build`.
* Ejecutar `pytest` en `sandboxes/MEGA-028-WEB/` para confirmar que `tests/test_smoke.py` sigue en verde y verificar que no existe ningún archivo ni referencia del panel de soporte.