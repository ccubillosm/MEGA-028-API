# MEGA-028-WEB-002 Especificación UX/UI y Contratos de Interfaz — Panel de Soporte

## 1. Sistema de Diseño, Paleta y Tokens (Light & Dark Mode — WCAG 2.1 AA)

Mantiene consistencia visual con el portal base (`MEGA-028-WEB-001`) y añade tokens semánticos para el ciclo de vida de `TicketStatus` definido en `support_openapi.json`.

| Token CSS | Light Mode | Dark Mode | Uso Principal | Contraste AA |
| --- | --- | --- | --- | --- |
| `--bg-canvas` | `#F8FAFC` | `#0F172A` | Fondo general de `/support` | Base |
| `--bg-surface` | `#FFFFFF` | `#1E293B` | Tarjetas (`TicketForm`, tabla, `TicketDetail`) | Base |
| `--border-subtle` | `#CBD5E1` | `#334155` | Bordes de inputs, tabla e historial | >= 3:1 UI |
| `--text-primary` | `#0F172A` | `#F8FAFC` | Títulos, asuntos, mensajes de historial | >= 14:1 |
| `--text-secondary` | `#475569` | `#CBD5E1` | Metadatos, fechas, contadores de caracteres | >= 7:1 |
| `--brand-primary` | `#1D4ED8` | `#3B82F6` | Botón "Enviar Ticket", "Responder", foco activo | >= 4.5:1 (blanco) |
| `--status-abierto` | `#1E40AF` / `#DBEAFE` | `#93C5FD` / `#1E3A8A` | Badge `abierto` | >= 7:1 |
| `--status-progreso` | `#92400E` / `#FEF3C7` | `#FCD34D` / `#78350F` | Badge `en_progreso` | >= 7:1 |
| `--status-resuelto` | `#065F46` / `#D1FAE5` | `#6EE7B7` / `#064E3B` | Badge `resuelto` | >= 7:1 |
| `--status-cerrado` | `#334155` / `#E2E8F0` | `#CBD5E1` / `#334155` | Badge `cerrado` | >= 7:1 |
| `--danger-action` | `#B91C1C` / `#FEE2E2` | `#FCA5A5` / `#7F1D1D` | Botón "Cerrar Ticket" (solo `soporte`) y errores inline | >= 7:1 |

**Tipografía y Layout:** `Inter, system-ui, sans-serif`; IDs (`TICK-001`) y marcas horarias en `tabular-nums`. Layout responsive de 2 columnas en escritorio (`lg:grid-cols-12`: 5 cols para `TicketForm` + `TicketDetail` o 7 cols para tabla filtrable + panel de detalle lateral).

## 2. Accesibilidad (WCAG 2.1 AA)

* **Navegación por teclado (`Tab`):** Orden secuencial lógico: barra de filtro (`ticket-filter-status`) -> filas/botones de tabla (`ticket-view-btn-{id}`) -> campos de `TicketForm` (`asunto` -> `categoria` -> `mensaje` -> `Enviar Ticket`) -> acciones de `TicketDetail` (`respuesta` -> `Enviar Respuesta` -> controles de agente `soporte`).
* **Indicador visual de foco:** `focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2` en todos los inputs, selects y botones.
* **Atributos ARIA:** Todos los campos usan `<label for="...">`, `aria-required="true"`, `aria-invalid` dinámico y `aria-describedby` apuntando a su error inline (`role="alert"`). Regiones de notificaciones con `aria-live="polite"`. Botones con `aria-label` descriptivo por ticket (ej. `Ver detalle del ticket TICK-001`).

## 3. Reglas Visuales de Validación y RBAC (BR-02 y BR-03)

* **Mapeo estricto con `support_openapi.json`:**
* `TicketCreateRequest`: `asunto` (obligatorio, 1..100 chars), `categoria` (obligatoria de lista predefinida: `tecnico`, `acceso`, `facturacion`, `general`), `descripcion` (etiqueta visual "Mensaje", mínimo 20 chars en UI y máximo 4000).
* `TicketUpdateRequest`: `respuesta` y/o `estado` (`abierto`, `en_progreso`, `resuelto`, `cerrado`).


* **Visibilidad por rol (`UserRole` de `auth_openapi.json`):**
* Rol **`cliente`**: visualiza solo sus tickets, puede crear nuevos y enviar respuestas en tickets abiertos/en progreso/resueltos. **NO se renderiza** `ticket-close-btn` ni selector de cambio de estado operativo.
* Rol **`soporte`** (Agente de Soporte): visualiza todos los tickets, puede responder, cambiar estado (`en_progreso`, `resuelto`) y ejecutar **Cerrar Ticket** (`ticket-close-btn`).
* Tickets en estado **`cerrado`**: muestran aviso `ticket-closed-notice` y ocultan/deshabilitan formulario de respuesta y botón de cierre (evitando `400 TICKET_CLOSED`).



## 4. Estados Visuales por Flujo

| Componente / Flujo | Idle | Loading | Error | Success / Empty |
| --- | --- | --- | --- | --- |
| **Creación (`TicketForm` -> `POST /api/support/tickets`)** | Campos limpios, contador de caracteres `0/20 mín.` | Botón `ticket-submit-btn` deshabilitado + spinner "Enviando..." | Errores inline por campo (`ticket-asunto-error`, `ticket-categoria-error`, `ticket-mensaje-error`) bloqueando HTTP, o `toast-error` | Limpia formulario, muestra `toast-success` y agrega ticket al inicio de `tickets-table` |
| **Tabla y Filtro (`SupportPage` -> `GET /api/support/tickets?estado=`)** | Selector de estado + tabla de tickets | Skeleton `tickets-loading-state` (`aria-busy="true"`) | `toast-error` (`401`/`500`) | Filas `ticket-row-{id}` o estado vacío `tickets-empty-state` |
| **Detalle e Historial (`TicketDetail` -> `GET /api/support/tickets/{id}`)** | Prompt `ticket-detail-empty` si no hay selección | Spinner en panel de detalle | `toast-error` (`403`/`404`) | Muestra asunto, descripción, badge de estado e historial cronológico `ticket-detail-history` |
| **Responder / Cerrar (`PATCH /api/support/tickets/{id}`)** | Textarea habilitado; `ticket-close-btn` solo para `soporte` | Botón activo deshabilitado + spinner | `ticket-reply-error` inline o `toast-error` (`400 TICKET_CLOSED` / `403`) | Agrega `TicketReply` al historial, actualiza estado en tabla y muestra `toast-success` |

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

## 6. Alcance Restringido

No se reimplementan `AuthContext`, `LoginPage` ni `InvoicesPage`. El módulo reutiliza la sesión Bearer vigente del portal existente.