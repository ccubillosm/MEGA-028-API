# MEGA-028-WEB-002 Plan de Implementación de Arquitectura

## 1. Diagrama de Secuencia (Mermaid.js)

```mermaid
sequenceDiagram
    participant Usuario as Usuario (Cliente o Soporte)
    participant SupportPage as SupportPage (/support)
    participant TicketForm as TicketForm
    participant TicketDetail as TicketDetail
    participant SupportApi as supportApi.ts (Bearer Auth)
    participant Backend as Backend Support API (/api/support)

    %% Flujo 1: Carga inicial y filtrado por estado
    Note over Usuario,Backend: Flujo 1 - Carga Inicial y Filtrado por Estado (GET /api/support/tickets)
    Usuario->>SupportPage: Accede a /support (protegido por ProtectedRoute y AuthContext)
    activate SupportPage
    SupportPage->>SupportApi: listSupportTickets(estado)
    activate SupportApi
    SupportApi->>Backend: GET /api/support/tickets?estado=... [Authorization: Bearer access_token]
    activate Backend
    Backend-->>SupportApi: 200 OK TicketListResponse o 401 ErrorResponse
    deactivate Backend
    SupportApi-->>SupportPage: Resultado de listado
    deactivate SupportApi
    deactivate SupportPage

    alt Respuesta 200 OK con tickets
        activate SupportPage
        SupportPage-->>Usuario: Renderiza tickets-table con ticket-row-{id} y ticket-status-{id}
        deactivate SupportPage
    else Respuesta 200 OK con lista vacia
        activate SupportPage
        SupportPage-->>Usuario: Muestra tickets-empty-state
        deactivate SupportPage
    else Error 401 o fallo de red
        activate SupportPage
        SupportPage-->>Usuario: Muestra toast-error o redirige a /login via AuthContext
        deactivate SupportPage
    end

    %% Flujo 2: Creacion de ticket con validacion estricta en cliente
    Note over Usuario,Backend: Flujo 2 - Creacion de Ticket (POST /api/support/tickets)
    Usuario->>TicketForm: Completa asunto, categoria, mensaje y pulsa ticket-submit-btn
    activate TicketForm
    TicketForm->>TicketForm: validateTicketForm(asunto 1..100, categoria valida, mensaje >= 20)
    deactivate TicketForm

    alt Validacion fallida en cliente (asunto vacio o mensaje menor a 20 chars)
        activate TicketForm
        TicketForm-->>Usuario: Bloquea HTTP y muestra ticket-asunto-error, ticket-categoria-error o ticket-mensaje-error
        deactivate TicketForm
    else Validacion exitosa en cliente
        activate TicketForm
        TicketForm->>SupportApi: createSupportTicket({ asunto, categoria, descripcion })
        activate SupportApi
        SupportApi->>Backend: POST /api/support/tickets [Authorization: Bearer access_token]
        activate Backend
        Backend-->>SupportApi: 201 Created TicketDetail
        deactivate Backend
        SupportApi-->>TicketForm: TicketDetail creado (estado abierto)
        deactivate SupportApi
        TicketForm->>SupportPage: onTicketCreated(createdTicket)
        deactivate TicketForm
        activate SupportPage
        SupportPage-->>Usuario: Agrega fila en tickets-table, selecciona detalle y muestra toast-success
        deactivate SupportPage
    end

    %% Flujo 3: Consulta de detalle, respuesta y cierre con RBAC
    Note over Usuario,Backend: Flujo 3 - Detalle, Respuesta y Cierre segun Rol (GET y PATCH /api/support/tickets/{id})
    Usuario->>SupportPage: Pulsa ticket-view-btn-{id}
    activate SupportPage
    SupportPage->>SupportApi: getSupportTicketById(id)
    activate SupportApi
    SupportApi->>Backend: GET /api/support/tickets/{id} [Authorization: Bearer access_token]
    activate Backend
    Backend-->>SupportApi: 200 OK TicketDetail (incluye respuestas)
    deactivate Backend
    SupportApi-->>SupportPage: TicketDetail
    deactivate SupportApi
    SupportPage->>TicketDetail: Renderiza detalle con currentUser.role
    deactivate SupportPage

    alt Usuario con rol cliente en ticket no cerrado
        activate TicketDetail
        TicketDetail-->>Usuario: Muestra historial y ticket-reply-form; NO renderiza ticket-close-btn ni ticket-status-select
        deactivate TicketDetail
    else Usuario con rol soporte en ticket no cerrado
        activate TicketDetail
        TicketDetail-->>Usuario: Muestra historial, ticket-reply-form, ticket-status-select y ticket-close-btn
        Usuario->>TicketDetail: Pulsa ticket-close-btn o envia respuesta
        TicketDetail->>SupportApi: updateSupportTicket(id, payload, currentUser.role)
        activate SupportApi
        SupportApi->>Backend: PATCH /api/support/tickets/{id} [Authorization: Bearer access_token]
        activate Backend
        Backend-->>SupportApi: 200 OK TicketDetail actualizado o 400 TICKET_CLOSED
        deactivate Backend
        SupportApi-->>TicketDetail: TicketDetail actualizado
        deactivate SupportApi
        TicketDetail->>SupportPage: onTicketUpdated(updatedTicket)
        deactivate TicketDetail
        activate SupportPage
        SupportPage-->>Usuario: Sincroniza estado en tickets-table y muestra toast-success
        deactivate SupportPage
    else Ticket en estado cerrado
        activate TicketDetail
        TicketDetail-->>Usuario: Muestra ticket-closed-notice y oculta ticket-reply-form y ticket-close-btn
        deactivate TicketDetail
    end

```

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

### 2.2 Política de Roles RBAC y Mapeo Contractual (BR-03)

El contrato upstream sellado `auth_openapi.json` y `support_openapi.json` define `UserRole = "cliente" | "soporte"`. Para alinear BR-03 con el contrato real sin inventar roles inexistentes:

* Se define una función pura `isSupportAgent(role: UserRole | undefined): boolean` que retorna `role === 'soporte'`.
* **Rol `cliente`:**
* Puede crear tickets (`POST /api/support/tickets`), listar/filtrar sus tickets (`GET /api/support/tickets`), ver detalle (`GET /api/support/tickets/{id}`) y enviar respuestas (`PATCH /api/support/tickets/{id}` con `{ respuesta }`).
* **Restricción visual:** `TicketDetail.tsx` NO renderiza `ticket-close-btn` ni `ticket-status-select`.
* **Restricción funcional (defensa en profundidad):** `supportApi.ts` rechaza localmente (sin emitir petición HTTP) cualquier llamada a `closeSupportTicket` o `updateSupportTicket` que intente cambiar `estado` (incluido `'cerrado'`) cuando `actorRole !== 'soporte'`, lanzando un `ApiError(403, 'FORBIDDEN', 'Solo un agente de soporte puede cambiar el estado o cerrar un ticket')`.


* **Rol `soporte`:**
* Visualiza todos los tickets devueltos por el backend, puede responder, cambiar `estado` (`abierto`, `en_progreso`, `resuelto`) y ejecutar `Cerrar Ticket` (`estado: 'cerrado'`).


* **Tickets cerrados (`estado === 'cerrado'`):**
* Para ambos roles se muestra `ticket-closed-notice`, se oculta `ticket-reply-form`, `ticket-status-select` y `ticket-close-btn`, y se maneja `400 TICKET_CLOSED` con `toast-error` si ocurre una condición de carrera en backend.



### 2.3 Cliente HTTP Tipado (`frontend/src/services/supportApi.ts`)

Reutiliza directamente la infraestructura HTTP, inyección automática de `Authorization: Bearer <access_token>`, renovación transparente ante `401` y clase `ApiError` ya implementadas en `frontend/src/services/api.ts` (BR-01), sin duplicar `AuthContext` ni lógica de tokens:

| Función Exportada | Método y Ruta OpenAPI | Parámetros / Body | Retorno Tipado |
| --- | --- | --- | --- |
| `listSupportTickets(estado?)` | `GET /api/support/tickets` | Query opcional `estado: TicketStatus` | `Promise<TicketListResponse>` |
| `createSupportTicket(payload)` | `POST /api/support/tickets` | `TicketCreateRequest` (`{ asunto, descripcion, categoria }`) | `Promise<TicketDetail>` |
| `getSupportTicketById(id)` | `GET /api/support/tickets/{id}` | Path `id: string` | `Promise<TicketDetail>` |
| `replyToSupportTicket(id, respuesta)` | `PATCH /api/support/tickets/{id}` | `{ respuesta: string }` | `Promise<TicketDetail>` |
| `updateSupportTicketStatus(id, estado, actorRole)` | `PATCH /api/support/tickets/{id}` | `{ estado: TicketStatus }` + guarda `isSupportAgent(actorRole)` | `Promise<TicketDetail>` |
| `closeSupportTicket(id, actorRole)` | `PATCH /api/support/tickets/{id}` | `{ estado: 'cerrado' }` + guarda `isSupportAgent(actorRole)` | `Promise<TicketDetail>` |

### 2.4 Esquema de Estado de Componentes

* **`SupportPage.tsx` (contenedor de ruta `/support`):**
* Consume `useAuth()` desde `AuthContext.tsx` para leer `user` (`id`, `email`, `full_name`, `role`).
* Estado: `tickets: TicketSummary[]`, `total: number`, `filterStatus: TicketStatus | ''`, `isLoadingList: boolean`, `selectedTicketId: string | null`, `selectedTicket: TicketDetail | null`, `isLoadingDetail: boolean`, `toasts: ToastMessage[]`.
* Mantiene sincronizados la fila de `tickets-table` y el panel `TicketDetail` al crear, responder, cambiar estado o cerrar un ticket.


* **`TicketForm.tsx`:**
* Props: `{ onCreated: (ticket: TicketDetail) => void; onError: (message: string) => void }`.
* Estado local: `asunto`, `categoria`, `mensaje` (mapeado a `descripcion` en `TicketCreateRequest`), `errors: TicketFormErrors`, `isSubmitting: boolean`.
* Validación pura `validateTicketForm`:
* `asunto.trim().length === 0` -> `"El asunto es obligatorio."`
* `asunto.trim().length > 100` -> `"El asunto no puede superar los 100 caracteres."`
* `!TICKET_CATEGORIES.some(c => c.value === categoria)` -> `"Debes seleccionar una categoría válida."`
* `mensaje.trim().length < 20` -> `"El mensaje debe tener al menos 20 caracteres."`
* `mensaje.trim().length > 4000` -> `"El mensaje no puede superar los 4000 caracteres."`




* **`TicketDetail.tsx`:**
* Props: `{ ticket: TicketDetail | null; isLoading: boolean; currentUserRole: UserRole; onTicketUpdated: (ticket: TicketDetail) => void; onSuccess: (msg: string) => void; onError: (msg: string) => void }`.
* Estado local: `replyText`, `replyError`, `isSubmittingReply`, `isUpdatingStatus`.



## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)

| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Creación exitosa de un ticket de soporte (Happy Path) | `support-page`, `ticket-form`, `ticket-asunto-input`, `ticket-categoria-select`, `ticket-mensaje-input`, `ticket-submit-btn`, `toast-container`, `toast-success`, `tickets-table`, `ticket-row-{id}`, `ticket-status-{id}` | Usuario autenticado en `/support` completa Asunto `"Error de acceso"`, Categoría `"tecnico"` ("Técnico") y Mensaje >= 20 caracteres y pulsa `ticket-submit-btn` (`TicketForm.handleSubmit` -> `supportApi.createSupportTicket`) | Se envía `POST /api/support/tickets` con header `Authorization: Bearer ...` y cuerpo `TicketCreateRequest` (`asunto`, `categoria`, `descripcion`); se muestra `toast-success`, se resetea el formulario y el ticket aparece en `tickets-table` con estado `abierto` |
| Validación de campos obligatorios en la creación de tickets (Edge Case 1) | `ticket-form`, `ticket-asunto-input`, `ticket-asunto-error`, `ticket-categoria-select`, `ticket-categoria-error`, `ticket-mensaje-input`, `ticket-mensaje-error`, `ticket-submit-btn` | Usuario deja Asunto vacío y escribe un Mensaje menor a 20 caracteres y pulsa `ticket-submit-btn` (`validateTicketForm`) | Se bloquea cualquier llamada HTTP (`fetch` no se invoca); se renderizan `ticket-asunto-error` ("El asunto es obligatorio.") y `ticket-mensaje-error` ("El mensaje debe tener al menos 20 caracteres.") con `role="alert"` y `aria-invalid="true"` |
| Restricción de permisos para cerrar tickets según el rol (Edge Case 2) | `support-role-badge`, `ticket-view-btn-{id}`, `ticket-detail-panel`, `ticket-detail-status`, `ticket-reply-form`, `ticket-close-btn` (ausente en DOM), `ticket-status-select` (ausente en DOM) | Usuario con rol `cliente` selecciona un ticket abierto en `TicketDetail.tsx` (`isSupportAgent('cliente') === false`) | `ticket-close-btn` y `ticket-status-select` no existen en el DOM; `closeSupportTicket` bloquea programáticamente el consumo del endpoint `PATCH` con `estado: 'cerrado'` lanzando `ApiError(403)` |
| Accesibilidad y navegación por teclado en el Panel de Soporte (Requisito No Funcional) | `support-page`, `theme-toggle-btn`, `ticket-filter-status`, `ticket-filter-reset-btn`, `ticket-view-btn-{id}`, `ticket-asunto-input`, `ticket-categoria-select`, `ticket-mensaje-input`, `ticket-submit-btn`, `ticket-reply-input`, `ticket-reply-submit-btn` | Usuario navega secuencialmente con tecla `Tab` entre filtro, tabla, `TicketForm` y `TicketDetail` | Todos los controles tienen `<label htmlFor>` o `aria-label` descriptivo, `aria-required`/`aria-invalid`/`aria-describedby` correctos, foco visible (`focus-ring` WCAG 2.1 AA) y orden de tabulación lógico |
| Filtrado por estado, historial de respuestas y cierre por agente (Criterios de alcance y BR-03) | `ticket-filter-status`, `ticket-filter-reset-btn`, `tickets-loading-state`, `tickets-empty-state`, `ticket-detail-history`, `ticket-reply-item-{id}`, `ticket-reply-input`, `ticket-reply-error`, `ticket-reply-submit-btn`, `ticket-status-select`, `ticket-close-btn`, `ticket-closed-notice`, `toast-error` | Cambio en `ticket-filter-status` (`listSupportTickets(estado)`), envío en `ticket-reply-form` (`replyToSupportTicket`) o clic en `ticket-close-btn` con rol `soporte` (`closeSupportTicket`) | Filtra invocando `GET /api/support/tickets?estado=...`; agrega respuesta a `ticket-detail-history`; al cerrar (rol `soporte`) actualiza estado a `cerrado`, muestra `ticket-closed-notice` y oculta acciones de edición |

## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-WEB/

* **`frontend/src/types/support.ts`** *(Crear)*: Define los tipos estrictos derivados de `support_openapi.json` (`TicketStatus`, `TICKET_CATEGORIES`, `TicketCategory`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketReply`, `TicketSummary`, `TicketDetail`, `TicketListResponse`, `TicketFormErrors`) y el helper RBAC `isSupportAgent(role)`.
* **`frontend/src/types/contracts.ts`** *(Modificar)*: Reexportar todos los tipos de `./support` sin alterar ninguna interfaz existente de `auth_openapi.json` ni `invoices_openapi.json`.
* **`frontend/src/services/api.ts`** *(Modificar — mínimo y retrocompatible)*: Exportar la función interna autenticada `requestJson` (o un helper equivalente que ya inyecta `Authorization: Bearer`, maneja refresh `401` y lanza `ApiError`) para que `supportApi.ts` la reutilice directamente sin duplicar lógica de autenticación.
* **`frontend/src/services/supportApi.ts`** *(Crear)*: Servicio HTTP tipado para el módulo de soporte (`listSupportTickets`, `createSupportTicket`, `getSupportTicketById`, `replyToSupportTicket`, `updateSupportTicketStatus`, `closeSupportTicket`) consumiendo exclusivamente las rutas de `support_openapi.json` y aplicando guarda funcional RBAC en acciones exclusivas de agente.
* **`frontend/src/components/TicketForm.tsx`** *(Crear)*: Formulario accesible de creación de tickets con validaciones inline de BR-02 (`asunto` 1..100, `categoria` predefinida, `mensaje` >= 20), contador de caracteres en vivo, estado Loading y todos los `data-testid` exigidos.
* **`frontend/src/components/TicketDetail.tsx`** *(Crear)*: Panel de detalle del ticket con descripción, badge de estado, historial cronológico (`ticket-detail-history` / `ticket-reply-item-{id}`), formulario de respuesta (`ticket-reply-form`), aviso de cerrado (`ticket-closed-notice`) y controles exclusivos de rol `soporte` (`ticket-status-select` y `ticket-close-btn`).
* **`frontend/src/pages/SupportPage.tsx`** *(Crear)*: Página principal de la ruta protegida `/support` que integra `PortalHeader`, insignia de rol (`support-role-badge`), `TicketForm`, tabla filtrable por estado (`ticket-filter-status`, `ticket-filter-reset-btn`, `tickets-loading-state`, `tickets-empty-state`, `tickets-table`), `TicketDetail` y `ToastContainer`.
* **`frontend/src/components/PortalHeader.tsx`** *(Modificar — mínimo y retrocompatible)*: Agregar barra de navegación accesible con enlaces `<Link>` a `/invoices` ("Facturas") y `/support` ("Soporte") indicando ruta activa (`aria-current="page"`), manteniendo intactos `portal-header`, `user-profile-badge`, `theme-toggle-btn` y `logout-btn` para preservar compatibilidad total con `portal.test.tsx`.
* **`frontend/src/App.tsx`** *(Modificar — mínimo)*: Registrar la ruta `<Route path="/support" element={<SupportPage/>} />` dentro del bloque existente `<Route element={<ProtectedRoute/>}>` sin modificar `/login`, `/invoices` ni `AuthProvider`.
* **`frontend/src/__tests__/support.test.tsx`** *(Crear)*: Suite completa de pruebas unitarias e integración con Vitest + React Testing Library cubriendo `supportApi.ts`, `TicketForm.tsx`, `TicketDetail.tsx` y `SupportPage.tsx` (Happy Path, Edge Case 1, Edge Case 2, Accesibilidad WCAG, filtrado por estado, respuesta y cierre por agente `soporte`).

## 5. Plan de Construcción Paso a Paso para el Agente Desarrollador

1. **Inspeccionar el código base existente de `MEGA-028-WEB`:**
* Leer `frontend/src/services/api.ts`, `frontend/src/context/AuthContext.tsx`, `frontend/src/components/PortalHeader.tsx`, `frontend/src/components/ToastContainer.tsx`, `frontend/src/types/contracts.ts`, `frontend/src/App.tsx` y `frontend/src/__tests__/portal.test.tsx`.
* Confirmar cómo `PortalHeader` maneja el toggle de tema (`theme-toggle-btn`), cómo `ToastContainer` recibe la prop de toasts y cómo `api.ts` implementa `requestJson` y `ApiError`.
* Verificar que no se modificará ningún archivo dentro de `contracts/`, `services/`, `AuthContext.tsx`, `LoginPage.tsx` ni `InvoicesPage.tsx`.


2. **Definir los tipos OpenAPI de soporte (`frontend/src/types/support.ts` y `frontend/src/types/contracts.ts`):**
* Crear `frontend/src/types/support.ts` con todas las interfaces y constantes de la Sección 2.1 más `isSupportAgent(role?: UserRole): boolean`.
* Agregar `export * from './support';` en `frontend/src/types/contracts.ts`.


3. **Exponer el helper HTTP autenticado y construir `frontend/src/services/supportApi.ts`:**
* En `frontend/src/services/api.ts`, exportar `requestJson` (si actualmente es privada) manteniendo exactamente su firma y comportamiento existente.
* Crear `frontend/src/services/supportApi.ts` importando `requestJson` y `ApiError` desde `./api`, implementando:
* `listSupportTickets(estado?: TicketStatus | '')`: llama `GET /api/support/tickets` o `GET /api/support/tickets?estado=${encodeURIComponent(estado)}` con `requiresAuth: true`.
* `createSupportTicket(payload: TicketCreateRequest)`: llama `POST /api/support/tickets` con `requiresAuth: true`.
* `getSupportTicketById(id: string)`: llama `GET /api/support/tickets/${encodeURIComponent(id)}` con `requiresAuth: true`.
* `replyToSupportTicket(id: string, respuesta: string)`: llama `PATCH /api/support/tickets/${encodeURIComponent(id)}` con body `{ respuesta }` y `requiresAuth: true`.
* `updateSupportTicketStatus(id: string, estado: TicketStatus, actorRole: UserRole)`: verifica `isSupportAgent(actorRole)` antes de invocar `PATCH`; si falla lanza `new ApiError(403, 'FORBIDDEN', 'Solo un agente de soporte puede cambiar el estado de un ticket')`.
* `closeSupportTicket(id: string, actorRole: UserRole)`: verifica `isSupportAgent(actorRole)` antes de invocar `PATCH` con `{ estado: 'cerrado' }`; si falla lanza `new ApiError(403, 'FORBIDDEN', 'No cuenta con los permisos necesarios para cerrar tickets')`.




4. **Implementar `frontend/src/components/TicketForm.tsx`:**
* Implementar `validateTicketForm` siguiendo exactamente BR-02 (`asunto` requerido 1..100 chars, `categoria` en `TICKET_CATEGORIES`, `mensaje` mínimo 20 y máximo 4000 chars).
* Renderizar `data-testid="ticket-form"` con `noValidate`, etiquetas `<label htmlFor>` enlazadas a `ticket-asunto-input`, `ticket-categoria-select` y `ticket-mensaje-input`, contador de caracteres (`{mensaje.trim().length} / 20 mín.`), atributos `aria-required="true"`, `aria-invalid`, `aria-describedby` y mensajes inline `role="alert"` (`ticket-asunto-error`, `ticket-categoria-error`, `ticket-mensaje-error`).
* En submit válido: deshabilitar `ticket-submit-btn` mostrando spinner + "Enviando...", invocar `createSupportTicket({ asunto: asunto.trim(), categoria, descripcion: mensaje.trim() })`, resetear formulario y notificar `onCreated(created)` o `onError(err.detail)`.


5. **Implementar `frontend/src/components/TicketDetail.tsx`:**
* Renderizar `data-testid="ticket-detail-panel"`. Si `isLoading`, mostrar indicador accesible; si `!ticket`, mostrar `data-testid="ticket-detail-empty"`.
* Mostrar folio, asunto, categoría, correo del titular, fecha, badge `data-testid="ticket-detail-status"`, descripción inicial y lista `data-testid="ticket-detail-history"` con cada elemento `data-testid="ticket-reply-item-${reply.id}"`.
* Evaluar `const canManageStatus = isSupportAgent(currentUserRole)` y `const isClosed = ticket.estado === 'cerrado'`.
* Renderizar `data-testid="ticket-status-select"` y `data-testid="ticket-close-btn"` **únicamente** cuando `canManageStatus && !isClosed`. Nunca renderizarlos para `cliente`.
* Si `isClosed`: renderizar `data-testid="ticket-closed-notice"` y no renderizar `ticket-reply-form`.
* Si `!isClosed`: renderizar `data-testid="ticket-reply-form"`, `data-testid="ticket-reply-input"`, `data-testid="ticket-reply-error"` y `data-testid="ticket-reply-submit-btn"`, validando texto no vacío antes de invocar `replyToSupportTicket`.


6. **Implementar `frontend/src/pages/SupportPage.tsx`:**
* Reutilizar `PortalHeader` y `ToastContainer` existentes (manteniendo `theme-toggle-btn` y `toast-container` / `toast-success` / `toast-error`).
* Renderizar `<main data-testid="support-page">` con encabezado, `data-testid="support-role-badge"` mostrando el rol activo (`user.role`), layout responsive de 2 columnas (`TicketForm` + tabla de tickets + `TicketDetail`).
* Implementar filtro por estado con `data-testid="ticket-filter-status"` y botón `data-testid="ticket-filter-reset-btn"` que disparen `listSupportTickets(estado)` mostrando `tickets-loading-state`, `tickets-empty-state` o `tickets-table` con `ticket-row-${t.id}`, `ticket-status-${t.id}` y `ticket-view-btn-${t.id}` (`aria-label={`Ver detalle del ticket ${t.id}`}`).
* Al seleccionar un ticket, invocar `getSupportTicketById(id)` y actualizar `selectedTicket`.
* Al recibir `onTicketCreated` desde `TicketForm`, anteponer el nuevo ticket en la lista (respetando filtro o limpiándolo), seleccionarlo y emitir `toast-success`.
* Al recibir `onTicketUpdated` desde `TicketDetail`, sincronizar `selectedTicket` y la fila correspondiente en `tickets` (eliminándola de la vista si deja de coincidir con `filterStatus`).


7. **Integrar ruta `/support` y navegación en el portal existente:**
* En `frontend/src/App.tsx`, importar `SupportPage` y añadir `<Route path="/support" element={<SupportPage/>} />` dentro del `<Route element={<ProtectedRoute/>}>` existente.
* En `frontend/src/components/PortalHeader.tsx`, añadir navegación accesible `<nav aria-label="Navegación principal">` con enlaces a `/invoices` y `/support`, verificando que todos los selectores `data-testid` previos permanezcan intactos.


8. **Implementar pruebas automatizadas (`frontend/src/__tests__/support.test.tsx`) y validar regresiones:**
* Escribir tests con Vitest + React Testing Library + `userEvent` mockeando `fetch` y utilizando `AuthProvider` + `MemoryRouter` en `/support`:
* **Happy Path (Creación):** usuario autenticado con Bearer token completa `TicketForm` ("Error de acceso", "tecnico", mensaje >= 20 chars), pulsa `ticket-submit-btn`, verifica `POST /api/support/tickets` con header `Authorization: Bearer ...` y body `{ asunto, categoria, descripcion }`, aparición de `toast-success` y nueva fila en `tickets-table`.
* **Edge Case 1 (Validaciones BR-02):** envío con asunto vacío y mensaje menor a 20 chars (y caso asunto > 100 chars) verifica que `fetch` NO se llama y se muestran `ticket-asunto-error` y `ticket-mensaje-error`.
* **Edge Case 2 (RBAC Cliente):** con usuario `role: 'cliente'` viendo un ticket abierto, verifica `expect(screen.queryByTestId('ticket-close-btn')).not.toBeInTheDocument()`, ausencia de `ticket-status-select`, y prueba unitaria directa sobre `closeSupportTicket('TICK-001', 'cliente')` asegurando rechazo con `ApiError(403)` sin invocar `fetch`.
* **Flujo Agente (`role: 'soporte'`):** verifica visibilidad de `ticket-status-select` y `ticket-close-btn`, ejecución de `PATCH /api/support/tickets/{id}` con `{ estado: 'cerrado' }`, transición a `ticket-closed-notice` y ocultamiento de `ticket-reply-form`.
* **Filtro por estado y respuesta:** cambio de `ticket-filter-status` dispara `GET /api/support/tickets?estado=abierto`; envío en `ticket-reply-form` dispara `PATCH` con `{ respuesta }` y actualiza `ticket-detail-history`.
* **Accesibilidad WCAG 2.1 AA:** navegación con `userEvent.tab()` a través de `ticket-filter-status`, tabla y `TicketForm`, verificando `<label>`, `aria-required`, `aria-invalid`, `aria-describedby` y `aria-label`.


* Ejecutar en `sandboxes/MEGA-028-WEB/frontend/`: `npm run typecheck`, `npm test -- --run` (confirmando que pasan tanto `portal.test.tsx` como `support.test.tsx`) y `npm run build`.
* Ejecutar `pytest` en `sandboxes/MEGA-028-WEB/` para confirmar que `tests/test_smoke.py` sigue en verde.