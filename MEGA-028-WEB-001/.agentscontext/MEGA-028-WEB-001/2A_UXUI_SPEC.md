# MEGA-028-WEB-001 Especificación UX/UI y Contratos de Interfaz

## 1. Sistema de Diseño, Paleta y Tokens (Light & Dark Mode — WCAG 2.1 AA)

| Token CSS | Light Mode | Dark Mode | Uso Principal | Contraste AA |
| --- | --- | --- | --- | --- |
| `--bg-canvas` | `#F8FAFC` | `#0F172A` | Fondo general del portal | Base |
| `--bg-surface` | `#FFFFFF` | `#1E293B` | Tarjetas, tabla de facturas y modal de detalle | Base |
| `--border-subtle` | `#CBD5E1` | `#334155` | Bordes de inputs, filas y divisores | >= 3:1 UI |
| `--text-primary` | `#0F172A` | `#F8FAFC` | Títulos, montos, etiquetas de formulario | >= 14:1 |
| `--text-secondary` | `#475569` | `#CBD5E1` | Fechas, subtítulos, metadatos de paginación | >= 7:1 |
| `--brand-primary` | `#1D4ED8` | `#3B82F6` | Botón primario, foco activo, enlaces | >= 4.5:1 (blanco) |
| `--brand-hover` | `#1E40AF` | `#2563EB` | Hover de acciones primarias | >= 6:1 |
| `--status-paid` | `#065F46` / `#D1FAE5` | `#6EE7B7` / `#064E3B` | Badge `PAID` | >= 7:1 |
| `--status-pending` | `#92400E` / `#FEF3C7` | `#FCD34D` / `#78350F` | Badge `PENDING` | >= 7:1 |
| `--status-overdue` | `#991B1B` / `#FEE2E2` | `#FCA5A5` / `#7F1D1D` | Badge `OVERDUE` y alertas de error | >= 7:1 |
| `--status-cancelled` | `#334155` / `#E2E8F0` | `#CBD5E1` / `#334155` | Badge `CANCELLED` | >= 7:1 |

**Tipografía y Ritmo:** `Inter, system-ui, sans-serif`; montos y folios en `tabular-nums`; escala base `14px` (tablas/labels) y `20px–24px` (encabezados). Espaciado en múltiplos de `4px` (`p-4`, `p-6`, `gap-4`).

## 2. Accesibilidad (WCAG 2.1 AA)

* **Foco visible:** Todos los controles interactivos aplican `focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2`.
* **Orden lógico en `LoginPage`:** `email` -> `password` -> botón `Iniciar Sesión` mediante tecla `Tab` sin trampas de foco.
* **Semántica ARIA:** Cada `<input>` y `<select>` vinculado explícitamente con `<label for="...">`, `aria-required="true"`, `aria-invalid` dinámico y `aria-describedby` en errores; alertas de error con `role="alert"` y `aria-live="assertive"`; toasts no bloqueantes con `aria-live="polite"`; modal con `role="dialog"`, `aria-modal="true"` y cierre con `Escape`.

## 3. Estados Visuales por Flujo

| Vista / Acción | Idle | Loading | Error | Success / Empty |
| --- | --- | --- | --- | --- |
| **Login (`POST /api/auth/login`)** | Inputs habilitados, botón "Iniciar Sesión" activo | Botón deshabilitado + spinner + texto "Validando..." | Banner `login-error-alert` (`401 Credenciales inválidas`) y foco conservado | Guarda `access_token` en `AuthContext`, consulta `/api/auth/me` y navega a `/invoices` |
| **Guard (`ProtectedRoute`)** | Sesión válida activa | Verificación inicial de sesión | Token ausente/expirado: redirige a `/login` mostrando `protected-redirect-notice` | Renderiza `InvoicesPage` |
| **Filtros y Tabla (`GET /api/invoices`)** | Inputs `start_date`, `end_date`, `status` y tabla poblada | Filas skeleton (`invoices-loading-state`) con `aria-busy="true"` | Validación local `start_date > end_date` (`filter-date-error`) o error API | Lista paginada (`PaginatedInvoiceResponse`) o estado vacío (`invoices-empty-state`) |
| **Descarga PDF (`GET /api/invoices/{id}/receipt`)** | Botón "Descargar PDF" habilitado | Solo el botón de esa fila se deshabilita (`disabled`) y muestra spinner (`invoice-download-spinner-{id}`) | Revierte a estado normal + toast `toast-error` (sin bloquear el resto de la UI) | Descarga `factura_{id}.pdf` + toast `toast-success` |
| **Detalle (`GET /api/invoices/{id}`)** | Modal oculto | Carga datos de `InvoiceDetail` | Toast de error (`403`/`404`) | Modal abierto mostrando `net_amount`, `tax_amount`, `total_amount`, `payment_method`, `paid_at` e `items` |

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

## 5. Alcance Restringido (BR-05)

Queda estrictamente excluida cualquier vista, enlace, pestaña o componente del panel de soporte técnico. Todos los tipos consumidos en frontend deben respetar exactamente `auth_openapi.json` e `invoices_openapi.json`.