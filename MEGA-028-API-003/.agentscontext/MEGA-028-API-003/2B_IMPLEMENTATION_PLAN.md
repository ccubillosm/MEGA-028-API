# MEGA-028-API-003 Plan de Implementación de Arquitectura

## 1. Diagrama de Secuencia (Mermaid.js)

```mermaid
sequenceDiagram
    participant Cliente as Cliente HTTP (Cliente o Soporte)
    participant Router as Support Router (/api/support)
    participant Guard as Auth Guard (backend.auth)
    participant Service as SupportService
    participant Repo as TicketRepository

    %% Flujo 1: Creacion de ticket (POST /api/support/tickets)
    Note over Cliente,Repo: Flujo 1 - Creacion de Ticket (POST /api/support/tickets)
    Cliente->>Router: POST /api/support/tickets { asunto, descripcion, categoria }
    activate Router
    Router->>Guard: get_current_user(Authorization Bearer token)
    activate Guard
    Guard-->>Router: UserResponse o AuthHTTPException 401
    deactivate Guard
    deactivate Router

    alt Token JWT valido y payload cumple validacion
        activate Router
        Router->>Service: create_ticket(payload, current_user)
        activate Service
        Service->>Repo: save(new_ticket con estado abierto y owner_id)
        activate Repo
        Repo-->>Service: TicketInDB
        deactivate Repo
        Service-->>Router: TicketDetail
        deactivate Service
        Router-->>Cliente: 201 Created TicketDetail (estado abierto)
        deactivate Router
    else Token ausente, expirado o invalido
        activate Router
        Router-->>Cliente: 401 Unauthorized ErrorResponse (UNAUTHORIZED)
        deactivate Router
    else Falta asunto o descripcion
        activate Router
        Router-->>Cliente: 422 Unprocessable Entity HTTPValidationError
        deactivate Router
    end

    %% Flujo 2: Listado de tickets con filtro por estado (GET /api/support/tickets)
    Note over Cliente,Repo: Flujo 2 - Listado de Tickets con Filtro (GET /api/support/tickets)
    Cliente->>Router: GET /api/support/tickets?estado=abierto [Authorization: Bearer token]
    activate Router
    Router->>Guard: get_current_user(credentials)
    activate Guard
    Guard-->>Router: UserResponse (id, email, role)
    deactivate Guard
    deactivate Router

    alt Token valido y rol soporte (Agente)
        activate Router
        Router->>Service: list_tickets(current_user, estado)
        activate Service
        Service->>Repo: list_all(estado)
        activate Repo
        Repo-->>Service: list[TicketInDB]
        deactivate Repo
        Service-->>Router: TicketListResponse (todos los tickets filtrados)
        deactivate Service
        Router-->>Cliente: 200 OK TicketListResponse
        deactivate Router
    else Token valido y rol cliente
        activate Router
        Router->>Service: list_tickets(current_user, estado)
        activate Service
        Service->>Repo: list_by_owner(current_user.id, estado)
        activate Repo
        Repo-->>Service: list[TicketInDB]
        deactivate Repo
        Service-->>Router: TicketListResponse (solo tickets propios)
        deactivate Service
        Router-->>Cliente: 200 OK TicketListResponse
        deactivate Router
    else Sin cabecera Authorization o token invalido
        activate Router
        Router-->>Cliente: 401 Unauthorized ErrorResponse (UNAUTHORIZED)
        deactivate Router
    end

    %% Flujo 3: Consulta de detalle con control de propiedad (GET /api/support/tickets/{id})
    Note over Cliente,Repo: Flujo 3 - Consulta de Detalle y RBAC (GET /api/support/tickets/{id})
    Cliente->>Router: GET /api/support/tickets/{id} [Authorization: Bearer token]
    activate Router
    Router->>Guard: get_current_user(credentials)
    activate Guard
    Guard-->>Router: UserResponse (id, email, role)
    deactivate Guard
    Router->>Service: get_ticket_by_id(ticket_id, current_user)
    activate Service
    Service->>Repo: get_by_id(ticket_id)
    activate Repo
    Repo-->>Service: TicketInDB o None
    deactivate Repo
    Service-->>Router: Resultado de existencia y autorizacion
    deactivate Service
    deactivate Router

    alt Ticket existe y usuario es soporte o titular del ticket
        activate Router
        Router-->>Cliente: 200 OK TicketDetail
        deactivate Router
    else Ticket existe pero cliente intenta acceder a ticket ajeno
        activate Router
        Router-->>Cliente: 403 Forbidden ErrorResponse (FORBIDDEN)
        deactivate Router
    else Ticket no existe
        activate Router
        Router-->>Cliente: 404 Not Found ErrorResponse (TICKET_NOT_FOUND)
        deactivate Router
    end

    %% Flujo 4: Actualizacion, respuesta y cierre (PATCH /api/support/tickets/{id})
    Note over Cliente,Repo: Flujo 4 - Respuesta y Cierre de Ticket (PATCH /api/support/tickets/{id})
    Cliente->>Router: PATCH /api/support/tickets/{id} { respuesta, estado }
    activate Router
    Router->>Guard: get_current_user(credentials)
    activate Guard
    Guard-->>Router: UserResponse (id, email, role)
    deactivate Guard
    Router->>Service: update_ticket(ticket_id, payload, current_user)
    activate Service
    Service->>Repo: get_by_id(ticket_id)
    activate Repo
    Repo-->>Service: TicketInDB o None
    deactivate Repo
    Service-->>Router: Validacion de permisos y ciclo de vida
    deactivate Service
    deactivate Router

    alt Ticket abierto, en_progreso o resuelto con permisos validos
        activate Router
        Router->>Service: apply_update_and_persist(ticket, payload, current_user)
        activate Service
        Service->>Repo: save(updated_ticket)
        activate Repo
        Repo-->>Service: TicketInDB
        deactivate Repo
        Service-->>Router: TicketDetail actualizado
        deactivate Service
        Router-->>Cliente: 200 OK TicketDetail
        deactivate Router
    else Ticket en estado cerrado
        activate Router
        Router-->>Cliente: 400 Bad Request ErrorResponse (TICKET_CLOSED)
        deactivate Router
    else Cliente intenta modificar ticket ajeno o transicion exclusiva de soporte
        activate Router
        Router-->>Cliente: 403 Forbidden ErrorResponse (FORBIDDEN)
        deactivate Router
    else Ticket no existe
        activate Router
        Router-->>Cliente: 404 Not Found ErrorResponse (TICKET_NOT_FOUND)
        deactivate Router
    end

```

## 2. Contratos de Datos y Esquema de Estado

### 2.1 Alineación con Contrato Upstream Sellado (`auth_openapi.json`)

Para respetar estrictamente el contrato sellado `services/MEGA-028-API-003/contracts/auth_openapi.json`:

* **Roles autorizados (`UserRole`):** Se utilizan exclusivamente los valores definidos en `auth_openapi.json`: `"cliente"` (usuario Cliente) y `"soporte"` (Agente de Soporte). No se introducen roles fuera de este enum.
* **Esquema de seguridad (`BearerAuth`):** Todas las rutas bajo `/api/support` reutilizan la dependencia `get_current_user` de `backend/auth/router.py` (esquema HTTP Bearer JWT), sin duplicar lógica de login, firma ni decodificación JWT.
* **Esquemas de error compartidos:** Las respuestas `400`, `401`, `403` y `404` usan exactamente `ErrorResponse` (`{ "detail": string, "code": string }`), y las respuestas `422` usan `HTTPValidationError` (`{ "detail": ValidationErrorItem[] }`), manteniendo paridad total con `auth_openapi.json`.

### 2.2 Enumeraciones y Modelos Pydantic (`backend/support/schemas.py`)

```python
from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from backend.auth.schemas import ErrorResponse, UserRole


class TicketStatus(str, Enum):
    ABIERTO = "abierto"
    EN_PROGRESO = "en_progreso"
    RESUELTO = "resuelto"
    CERRADO = "cerrado"


class TicketReply(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., examples=["REP-001"])
    author_id: str = Field(..., examples=["usr-soporte-001"])
    author_email: EmailStr = Field(..., examples=["soporte_test@example.com"])
    author_role: UserRole = Field(..., examples=[UserRole.SOPORTE])
    mensaje: str = Field(..., min_length=1, examples=["Hemos revisado su cuenta y restablecido el acceso."])
    created_at: datetime = Field(..., examples=["2026-12-22T20:15:00Z"])


class TicketCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    asunto: str = Field(..., min_length=1, max_length=200, examples=["Error de login"])
    descripcion: str = Field(..., min_length=1, max_length=4000, examples=["No puedo acceder a mi cuenta"])
    categoria: str = Field(default="general", min_length=1, max_length=60, examples=["acceso"])


class TicketUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    respuesta: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=4000,
        examples=["Se aplicó la corrección en la sesión."],
    )
    estado: Optional[TicketStatus] = Field(default=None, examples=[TicketStatus.EN_PROGRESO])

    @model_validator(mode="after")
    def validate_at_least_one_field(self) -> "TicketUpdateRequest":
        if self.respuesta is None and self.estado is None:
            raise ValueError("Debe proporcionar al menos 'respuesta' o 'estado' para actualizar el ticket")
        return self


class TicketSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., examples=["TICK-001"])
    asunto: str = Field(..., examples=["Error de login"])
    categoria: str = Field(..., examples=["acceso"])
    estado: TicketStatus = Field(..., examples=[TicketStatus.ABIERTO])
    owner_id: str = Field(..., examples=["usr-cliente-001"])
    owner_email: EmailStr = Field(..., examples=["cliente_test@example.com"])
    created_at: datetime = Field(..., examples=["2026-12-22T20:00:00Z"])
    updated_at: datetime = Field(..., examples=["2026-12-22T20:00:00Z"])


class TicketDetail(TicketSummary):
    descripcion: str = Field(..., examples=["No puedo acceder a mi cuenta"])
    respuestas: List[TicketReply] = Field(default_factory=list)


class TicketListResponse(BaseModel):
    items: List[TicketSummary]
    total: int = Field(..., ge=0, examples=[1])


class TicketInDB(TicketDetail):
    """Modelo interno persistido en TicketRepository."""
    pass

```

### 2.3 Reglas de Negocio, Permisos RBAC y Máquina de Estados (`backend/support/service.py`)

| Componente | Especificación Técnica | Regla de Negocio |
| --- | --- | --- |
| **Autenticación JWT** | Todos los endpoints bajo `/api/support` inyectan `Depends(get_current_user)` desde `backend/auth/router.py`. Sin token o con token inválido se retorna `401 Unauthorized` con `ErrorResponse`. | BR-01 |
| **Control de Acceso `cliente` vs `soporte`** | `cliente`: puede ejecutar `POST /api/support/tickets`; en `GET /api/support/tickets` solo recibe tickets con `owner_id == current_user.id`; en `GET`/`PATCH /api/support/tickets/{id}` recibe `403 Forbidden` (`code="FORBIDDEN"`) si el ticket pertenece a otro usuario. En `PATCH`, un `cliente` puede agregar `respuesta` y/o cerrar su propio ticket (`estado="cerrado"`); intentar establecer estados operativos de agente (`en_progreso`, `resuelto`) retorna `403 Forbidden`. `soporte` (Agente): puede listar todos los tickets, consultar cualquier ticket y actualizar/responder/transicionar cualquier ticket no cerrado. | BR-02 |
| **Máquina de Estados del Ticket** | Estados válidos: `abierto`, `en_progreso`, `resuelto`, `cerrado`. Estado inicial en `POST`: siempre `abierto`. Si un ticket está en estado `cerrado`, cualquier `PATCH` (ya sea de `cliente` o `soporte`) es rechazado con `400 Bad Request` (`ErrorResponse(detail="No se pueden modificar tickets cerrados", code="TICKET_CLOSED")`). | BR-03, BR-04 |
| **Orden de Evaluación en `PATCH`** | 1) Validación JWT (`401`); 2) Validación de esquema Pydantic (`422`); 3) Búsqueda por ID (`404`, `code="TICKET_NOT_FOUND"`); 4) Control de acceso por rol/propietario (`403`, `code="FORBIDDEN"`); 5) Verificación de inmutabilidad de estado `cerrado` (`400`, `code="TICKET_CLOSED"`); 6) Validación de transición permitida por rol (`403`) y persistencia (`200`). | BR-01, BR-02, BR-03 |
| **Repositorio Semilla Determinista** | `TicketRepository` en memoria con secuencia incremental `TICK-001`, `TICK-002`, etc. (y soporte para sembrar/resetear estado en pruebas). Semilla base alineada a los usuarios de `backend/auth/service.py`, incluyendo un ticket abierto de `cliente_test@example.com` (`TICK-001`) y un ticket cerrado (`TICK-999`) para facilitar pruebas de ciclo de vida y E2E. | BR-02, BR-03 |
| **Contrato OpenAPI de Soporte** | Exportado formalmente en `contracts/support_openapi.json` en formato OpenAPI `3.0.3`, sincronizado con `backend/support/router.py` y compatible con `BearerAuth` y `ErrorResponse` de `auth_openapi.json`. | BR-05 |

### 2.4 Endpoints Expuestos

| Método | Ruta | Seguridad / Permisos | Parámetros / Payload | Respuestas Documentadas |
| --- | --- | --- | --- | --- |
| `POST` | `/api/support/tickets` | `BearerAuth` (`cliente` o `soporte`) | Body `TicketCreateRequest` (`asunto`, `descripcion`, `categoria` opcional) | `201` (`TicketDetail`), `401` (`ErrorResponse`), `422` (`HTTPValidationError`) |
| `GET` | `/api/support/tickets` | `BearerAuth` (`cliente`: solo propios; `soporte`: todos) | Query `estado` opcional (`abierto`, `en_progreso`, `resuelto`, `cerrado`) | `200` (`TicketListResponse`), `401` (`ErrorResponse`), `422` (`HTTPValidationError`) |
| `GET` | `/api/support/tickets/{id}` | `BearerAuth` (`cliente`: solo propio; `soporte`: cualquiera) | Path `id: str` | `200` (`TicketDetail`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |
| `PATCH` | `/api/support/tickets/{id}` | `BearerAuth` (`cliente`: solo propio; `soporte`: cualquiera) | Path `id: str`, Body `TicketUpdateRequest` (`respuesta` y/o `estado`) | `200` (`TicketDetail`), `400` (`ErrorResponse`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`), `422` (`HTTPValidationError`) |

## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)

| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Creación exitosa de un ticket por parte de un cliente (Happy Path) | N/A (Backend API — Ruta `POST /api/support/tickets`, Handler `create_ticket_endpoint` y `SupportService.create_ticket`) | Cliente autenticado con Bearer JWT envía `POST /api/support/tickets` con `asunto: "Error de login"` y `descripcion: "No puedo acceder a mi cuenta"` | HTTP `201 Created` con `TicketDetail` conteniendo `id` generado, `estado="abierto"`, `owner_email` del cliente y persistencia verificable en `TicketRepository` |
| Intento de actualizar un ticket cerrado (Edge Case) | N/A (Backend API — Ruta `PATCH /api/support/tickets/{id}`, Handler `update_ticket_endpoint` y `SupportService.update_ticket`) | Usuario con rol `soporte` (Agente) envía `PATCH /api/support/tickets/TICK-999` (estado `cerrado`) con nueva `respuesta` | HTTP `400 Bad Request` con `ErrorResponse` (`code="TICKET_CLOSED"`, `detail="No se pueden modificar tickets cerrados"`) sin alterar el ticket |
| Acceso no autorizado a tickets de otro cliente (Edge Case / Validación de Permisos) | N/A (Backend API — Ruta `GET /api/support/tickets/{id}`, Handler `get_ticket_endpoint` y `SupportService.get_ticket_by_id`) | Cliente 2 autenticado solicita `GET /api/support/tickets/TICK-001` perteneciente a Cliente 1 | HTTP `403 Forbidden` con `ErrorResponse` (`code="FORBIDDEN"`, `detail="No cuenta con los permisos necesarios para acceder a este ticket"`) |
| Requisito No Funcional de Seguridad y Contrato OpenAPI | N/A (Backend API — Ruta `GET /api/support/tickets`, Dependencia `get_current_user` y función `export_support_openapi`) | Usuario anónimo invoca `GET /api/support/tickets` sin cabecera `Authorization` y suite valida `contracts/support_openapi.json` | HTTP `401 Unauthorized` con `ErrorResponse` (`code="UNAUTHORIZED"`) y contrato `contracts/support_openapi.json` válido en OpenAPI `3.0.3` alineado a `auth_openapi.json` |

## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-API/

* **`backend/support/__init__.py`** *(Crear)*: Expone `support_router`, `support_service`, `ticket_repository` y `SupportHTTPException`.
* **`backend/support/schemas.py`** *(Crear)*: Define `TicketStatus`, `TicketReply`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketSummary`, `TicketDetail`, `TicketListResponse` y `TicketInDB`, reutilizando `UserRole` y `ErrorResponse` desde `backend/auth/schemas.py`.
* **`backend/support/service.py`** *(Crear)*: Implementa `SupportHTTPException`, `TicketRepository` (almacenamiento en memoria thread-safe con semilla determinista y generación de IDs `TICK-XXX` / `REP-XXX`) y `SupportService` con reglas RBAC (`cliente` vs `soporte`), filtro por `estado`, respuestas y máquina de estados con bloqueo de tickets cerrados.
* **`backend/support/router.py`** *(Crear)*: Define `APIRouter(prefix="/api/support", tags=["Support"])` protegido con `Depends(get_current_user)` y expone `POST /tickets`, `GET /tickets`, `GET /tickets/{id}` y `PATCH /tickets/{id}` con respuestas documentadas `200`, `201`, `400`, `401`, `403`, `404` y `422`.
* **`main.py`** *(Modificar)*: Registra `support_router` y el exception handler para `SupportHTTPException` devolviendo `ErrorResponse` (`{ "detail": ..., "code": ... }`); añade `export_support_openapi(output_path: Path = Path("contracts/support_openapi.json"))` sin alterar rutas ni contratos previos de autenticación o facturas.
* **`app/main.py`** *(Revisar / Modificar si es el entrypoint activo)*: Verificar si `app/main.py` expone la instancia `app` utilizada por `tests/conftest.py`; en caso afirmativo, registrar allí `support_router` y el handler de `SupportHTTPException` evitando duplicaciones.
* **`contracts/support_openapi.json`** *(Crear)*: Especificación declarativa OpenAPI `3.0.3` del dominio de soporte, idéntica al contrato sellado al final de este documento y sincronizada con `backend/support/router.py`.
* **`backend/tests/test_support.py`** *(Crear)*: Suite Pytest con `TestClient` cubriendo creación `201`, listado filtrado por `estado`, aislamiento por propietario (`cliente_1` vs `cliente_2` -> `403`), visibilidad y gestión completa para `soporte`, respuestas y cierre, rechazo `400` en ticket `cerrado`, rechazo `401` sin JWT, rechazo `404` por ID inexistente, validación `422` y verificación del archivo `contracts/support_openapi.json`.

## 5. Plan de Construcción Paso a Paso para el Agente Desarrollador

1. **Inspeccionar la integración real de autenticación y entrypoint:**
* Leer `main.py`, `app/main.py`, `backend/auth/router.py`, `backend/auth/service.py`, `backend/auth/schemas.py` y `services/MEGA-028-API-003/contracts/auth_openapi.json`.
* Confirmar el nombre exacto de la dependencia `get_current_user`, los campos de `UserResponse` (`id`, `email`, `full_name`, `role`, `is_active`), el formato exacto de `ErrorResponse` (`detail`, `code`) y los usuarios semilla registrados en `UserRepository`.


2. **Crear paquete `backend/support` y modelos de datos (`backend/support/schemas.py`):**
* Crear `backend/support/__init__.py`.
* Implementar `backend/support/schemas.py` con `TicketStatus`, `TicketReply`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketSummary`, `TicketDetail`, `TicketListResponse` y `TicketInDB`.
* Validar en `TicketCreateRequest` que `asunto` y `descripcion` no estén vacíos ni compuestos solo por espacios (`strip()`), y en `TicketUpdateRequest` que al menos `respuesta` o `estado` esté presente.


3. **Implementar repositorio y lógica de negocio (`backend/support/service.py`):**
* Crear `SupportHTTPException(Exception)` con atributos `status_code: int`, `detail: str` y `code: str`.
* Implementar `TicketRepository` en memoria con métodos `create`, `get_by_id`, `list_all(estado)`, `list_by_owner(owner_id, estado)`, `save` y `reset_seed()`.
* Configurar `reset_seed()` para cargar tickets semilla deterministas (incluyendo `TICK-001` en estado `abierto` perteneciente al cliente semilla y `TICK-999` en estado `cerrado` para pruebas de inmutabilidad) y generar nuevos IDs correlativos (`TICK-002`, `TICK-003`, ...).
* Implementar `SupportService`:
* `create_ticket(payload, current_user) -> TicketDetail`: crea ticket con `estado=TicketStatus.ABIERTO`, `owner_id=current_user.id`, `owner_email=current_user.email`, timestamps UTC y lista `respuestas=[]`.
* `list_tickets(current_user, estado) -> TicketListResponse`: si `current_user.role == UserRole.SOPORTE`, retorna todos los tickets filtrados por `estado`; si es `UserRole.CLIENTE`, retorna solo sus tickets propios filtrados por `estado`, ordenados por `created_at` descendente.
* `get_ticket_by_id(ticket_id, current_user) -> TicketDetail`: si no existe lanzar `404` (`TICKET_NOT_FOUND`); si es `cliente` y `ticket.owner_id != current_user.id` lanzar `403` (`FORBIDDEN`).
* `update_ticket(ticket_id, payload, current_user) -> TicketDetail`: aplicar el orden estricto de validación (`404` -> `403` propietario -> `400` si `ticket.estado == TicketStatus.CERRADO` -> `403` si `cliente` intenta asignar `en_progreso` o `resuelto`), agregar `TicketReply` si viene `respuesta`, actualizar `estado` si viene `estado`, refrescar `updated_at` y persistir.




4. **Implementar endpoints FastAPI (`backend/support/router.py`):**
* Crear `router = APIRouter(prefix="/api/support", tags=["Support"])`.
* Declarar `POST "/tickets"` (`status_code=201`, `response_model=TicketDetail`) con `Depends(get_current_user)` y respuestas documentadas `401` (`ErrorResponse`) y `422` (`HTTPValidationError`).
* Declarar `GET "/tickets"` (`response_model=TicketListResponse`) con parámetro query `estado: Optional[TicketStatus] = Query(default=None)` y respuestas `401` y `422`.
* Declarar `GET "/tickets/{id}"` (`response_model=TicketDetail`) con respuestas `401`, `403` y `404`.
* Declarar `PATCH "/tickets/{id}"` (`response_model=TicketDetail`) con respuestas `400`, `401`, `403`, `404` y `422`.


5. **Registrar el router en la aplicación y exportar `contracts/support_openapi.json`:**
* Registrar `support_router` y el exception handler de `SupportHTTPException` en `main.py` (y en `app/main.py` si es el entrypoint activo) devolviendo `JSONResponse(status_code=exc.status_code, content={"detail": exc.detail, "code": exc.code})`.
* Implementar `export_support_openapi(output_path: Path = Path("contracts/support_openapi.json"))` y materializar `contracts/support_openapi.json` en formato OpenAPI `3.0.3`, manteniendo sincronía exacta con los endpoints y esquemas definidos en `backend/support/router.py`.


6. **Construir la suite de pruebas (`backend/tests/test_support.py`) y validar todo el workspace:**
* Usar tokens JWT emitidos mediante el servicio de autenticación existente (incluyendo dos usuarios `cliente` distintos y un usuario `soporte` para validar el escenario de acceso cruzado entre `cliente_1` y `cliente_2`).
* Cubrir todos los escenarios Gherkin y reglas BR-01 a BR-05:
* `POST /api/support/tickets` por cliente retorna `201`, ID válido, `estado == "abierto"` y `owner_email` del cliente.
* `GET /api/support/tickets` sin token retorna `401` (`ErrorResponse`).
* `GET /api/support/tickets` y `GET /api/support/tickets?estado=abierto` filtran por propietario para `cliente` y muestran todos los tickets para `soporte`.
* `GET /api/support/tickets/TICK-001` por otro cliente retorna `403`; por su titular o por `soporte` retorna `200`; para ID inexistente retorna `404`.
* Ciclo de vida completo con `PATCH /api/support/tickets/{id}`: agente responde y pasa de `abierto` -> `en_progreso` -> `resuelto` -> `cerrado` (`200`), verificando acumulación en `respuestas`.
* `PATCH /api/support/tickets/TICK-999` sobre ticket `cerrado` retorna `400` con `code == "TICKET_CLOSED"`.
* Payload inválido en `POST` (sin `asunto` o `descripcion`) o `PATCH` vacío retorna `422`.
* Validación de `contracts/support_openapi.json`: JSON OpenAPI `3.0.3` válido, `BearerAuth` presente, las 4 operaciones bajo `/api/support/tickets*`, esquemas de ticket y códigos `200`, `201`, `400`, `401`, `403`, `404` y `422`.


* Ejecutar `pytest -v` en `sandboxes/MEGA-028-API/` y confirmar que pasan todas las pruebas existentes (`test_smoke.py`, `test_auth.py`, `test_invoices.py`) junto con `backend/tests/test_support.py`, sin duplicar autenticación ni introducir lógica de facturación o UI.



===CONTRACT:support_openapi.json===
{
"openapi": "3.0.3",
"info": {
"title": "MEGA-028 API - Servicio de Panel de Soporte y Gestión de Tickets",
"description": "Contrato OpenAPI 3.0.3 para la creación, consulta filtrada por estado, respuesta y cierre de tickets de soporte técnico, protegido con Bearer JWT y control de acceso basado en roles (cliente y soporte) conforme a auth_openapi.json.",
"version": "1.0.0"
},
"servers": [
{
"url": "/",
"description": "Servidor actual"
}
],
"tags": [
{
"name": "Support",
"description": "Operaciones de gestión y ciclo de vida de tickets de soporte técnico."
}
],
"paths": {
"/api/support/tickets": {
"post": {
"tags": ["Support"],
"summary": "Crear un nuevo ticket de soporte",
"description": "Crea un ticket asociado al usuario autenticado con estado inicial 'abierto'. Requiere asunto y descripcion.",
"operationId": "createSupportTicket",
"security": [
{
"BearerAuth": []
}
],
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/TicketCreateRequest"
}
}
}
},
"responses": {
"201": {
"description": "Ticket creado exitosamente en estado abierto",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/TicketDetail"
}
}
}
},
"401": {
"description": "Token JWT ausente, inválido o expirado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "Token de autenticación requerido",
"code": "UNAUTHORIZED"
}
}
}
},
"422": {
"description": "Error de validación en el cuerpo de la petición",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/HTTPValidationError"
}
}
}
}
}
},
"get": {
"tags": ["Support"],
"summary": "Listar tickets de soporte con filtro opcional por estado",
"description": "Retorna únicamente los tickets propios cuando el rol autenticado es 'cliente' y todos los tickets del sistema cuando el rol es 'soporte'. Permite filtrar por estado.",
"operationId": "listSupportTickets",
"security": [
{
"BearerAuth": []
}
],
"parameters": [
{
"name": "estado",
"in": "query",
"required": false,
"description": "Filtra los tickets por su estado dentro del ciclo de vida.",
"schema": {
"$ref": "#/components/schemas/TicketStatus"
}
}
],
"responses": {
"200": {
"description": "Listado de tickets autorizados para el usuario autenticado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/TicketListResponse"
}
}
}
},
"401": {
"description": "Token JWT ausente, inválido o expirado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "Token de autenticación requerido",
"code": "UNAUTHORIZED"
}
}
}
},
"422": {
"description": "Parámetro de consulta estado inválido",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/HTTPValidationError"
}
}
}
}
}
}
},
"/api/support/tickets/{id}": {
"get": {
"tags": ["Support"],
"summary": "Consultar detalle de un ticket de soporte",
"description": "Obtiene el detalle completo y el historial de respuestas de un ticket. Un usuario con rol 'cliente' solo puede consultar sus propios tickets; un usuario con rol 'soporte' puede consultar cualquier ticket.",
"operationId": "getSupportTicketById",
"security": [
{
"BearerAuth": []
}
],
"parameters": [
{
"name": "id",
"in": "path",
"required": true,
"description": "Identificador único del ticket (ej. TICK-001).",
"schema": {
"type": "string",
"example": "TICK-001"
}
}
],
"responses": {
"200": {
"description": "Detalle del ticket solicitado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/TicketDetail"
}
}
}
},
"401": {
"description": "Token JWT ausente, inválido o expirado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "Token de autenticación requerido",
"code": "UNAUTHORIZED"
}
}
}
},
"403": {
"description": "Acceso denegado por intentar consultar un ticket perteneciente a otro usuario",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "No cuenta con los permisos necesarios para acceder a este ticket",
"code": "FORBIDDEN"
}
}
}
},
"404": {
"description": "Ticket no encontrado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "Ticket 'TICK-9999' no encontrado",
"code": "TICKET_NOT_FOUND"
}
}
}
}
}
},
"patch": {
"tags": ["Support"],
"summary": "Responder o actualizar el estado de un ticket de soporte",
"description": "Agrega una nueva respuesta y/o actualiza el estado del ticket. Rechaza con 400 cualquier intento de modificar un ticket en estado 'cerrado'. Un 'cliente' solo puede actualizar su propio ticket (agregar respuesta o cerrar); un agente con rol 'soporte' puede actualizar cualquier ticket no cerrado.",
"operationId": "updateSupportTicket",
"security": [
{
"BearerAuth": []
}
],
"parameters": [
{
"name": "id",
"in": "path",
"required": true,
"description": "Identificador único del ticket a actualizar (ej. TICK-001).",
"schema": {
"type": "string",
"example": "TICK-001"
}
}
],
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/TicketUpdateRequest"
}
}
}
},
"responses": {
"200": {
"description": "Ticket actualizado exitosamente",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/TicketDetail"
}
}
}
},
"400": {
"description": "El ticket se encuentra cerrado y no admite nuevas actualizaciones ni respuestas",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "No se pueden modificar tickets cerrados",
"code": "TICKET_CLOSED"
}
}
}
},
"401": {
"description": "Token JWT ausente, inválido o expirado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "Token de autenticación requerido",
"code": "UNAUTHORIZED"
}
}
}
},
"403": {
"description": "El usuario no posee permisos para modificar el ticket o aplicar el estado solicitado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "No cuenta con los permisos necesarios para modificar este ticket",
"code": "FORBIDDEN"
}
}
}
},
"404": {
"description": "Ticket no encontrado",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/ErrorResponse"
},
"example": {
"detail": "Ticket 'TICK-9999' no encontrado",
"code": "TICKET_NOT_FOUND"
}
}
}
},
"422": {
"description": "Error de validación en el cuerpo de actualización",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/HTTPValidationError"
}
}
}
}
}
}
}
},
"components": {
"securitySchemes": {
"BearerAuth": {
"type": "http",
"scheme": "bearer",
"bearerFormat": "JWT",
"description": "Token de acceso JWT enviado como Authorization: Bearer <access_token>"
}
},
"schemas": {
"UserRole": {
"type": "string",
"title": "UserRole",
"enum": ["cliente", "soporte"],
"description": "Rol autorizado del usuario dentro del sistema según auth_openapi.json."
},
"TicketStatus": {
"type": "string",
"title": "TicketStatus",
"enum": ["abierto", "en_progreso", "resuelto", "cerrado"],
"description": "Estado del ciclo de vida del ticket de soporte."
},
"TicketCreateRequest": {
"type": "object",
"title": "TicketCreateRequest",
"required": ["asunto", "descripcion"],
"additionalProperties": false,
"properties": {
"asunto": {
"type": "string",
"minLength": 1,
"maxLength": 200,
"example": "Error de login"
},
"descripcion": {
"type": "string",
"minLength": 1,
"maxLength": 4000,
"example": "No puedo acceder a mi cuenta"
},
"categoria": {
"type": "string",
"minLength": 1,
"maxLength": 60,
"default": "general",
"example": "acceso"
}
}
},
"TicketUpdateRequest": {
"type": "object",
"title": "TicketUpdateRequest",
"additionalProperties": false,
"description": "Debe incluir al menos uno de los campos: respuesta o estado.",
"properties": {
"respuesta": {
"type": "string",
"minLength": 1,
"maxLength": 4000,
"nullable": true,
"example": "Hemos revisado su incidencia y restablecido su sesión."
},
"estado": {
"$ref": "#/components/schemas/TicketStatus"
}
}
},
"TicketReply": {
"type": "object",
"title": "TicketReply",
"required": ["id", "author_id", "author_email", "author_role", "mensaje", "created_at"],
"properties": {
"id": {
"type": "string",
"example": "REP-001"
},
"author_id": {
"type": "string",
"example": "usr-soporte-001"
},
"author_email": {
"type": "string",
"format": "email",
"example": "soporte_test@example.com"
},
"author_role": {
"$ref": "#/components/schemas/UserRole"
},
"mensaje": {
"type": "string",
"example": "Hemos revisado su incidencia y restablecido su sesión."
},
"created_at": {
"type": "string",
"format": "date-time",
"example": "2026-12-22T20:15:00Z"
}
}
},
"TicketSummary": {
"type": "object",
"title": "TicketSummary",
"required": ["id", "asunto", "categoria", "estado", "owner_id", "owner_email", "created_at", "updated_at"],
"properties": {
"id": {
"type": "string",
"example": "TICK-001"
},
"asunto": {
"type": "string",
"example": "Error de login"
},
"categoria": {
"type": "string",
"example": "acceso"
},
"estado": {
"$ref": "#/components/schemas/TicketStatus"
},
"owner_id": {
"type": "string",
"example": "usr-cliente-001"
},
"owner_email": {
"type": "string",
"format": "email",
"example": "cliente_test@example.com"
},
"created_at": {
"type": "string",
"format": "date-time",
"example": "2026-12-22T20:00:00Z"
},
"updated_at": {
"type": "string",
"format": "date-time",
"example": "2026-12-22T20:00:00Z"
}
}
},
"TicketDetail": {
"type": "object",
"title": "TicketDetail",
"required": ["id", "asunto", "categoria", "estado", "owner_id", "owner_email", "created_at", "updated_at", "descripcion", "respuestas"],
"properties": {
"id": {
"type": "string",
"example": "TICK-001"
},
"asunto": {
"type": "string",
"example": "Error de login"
},
"categoria": {
"type": "string",
"example": "acceso"
},
"estado": {
"$ref": "#/components/schemas/TicketStatus"
},
"owner_id": {
"type": "string",
"example": "usr-cliente-001"
},
"owner_email": {
"type": "string",
"format": "email",
"example": "cliente_test@example.com"
},
"created_at": {
"type": "string",
"format": "date-time",
"example": "2026-12-22T20:00:00Z"
},
"updated_at": {
"type": "string",
"format": "date-time",
"example": "2026-12-22T20:15:00Z"
},
"descripcion": {
"type": "string",
"example": "No puedo acceder a mi cuenta"
},
"respuestas": {
"type": "array",
"items": {
"$ref": "#/components/schemas/TicketReply"
}
}
}
},
"TicketListResponse": {
"type": "object",
"title": "TicketListResponse",
"required": ["items", "total"],
"properties": {
"items": {
"type": "array",
"items": {
"$ref": "#/components/schemas/TicketSummary"
}
},
"total": {
"type": "integer",
"minimum": 0,
"example": 1
}
}
},
"ErrorResponse": {
"type": "object",
"title": "ErrorResponse",
"required": ["detail", "code"],
"properties": {
"detail": {
"type": "string",
"example": "No se pueden modificar tickets cerrados"
},
"code": {
"type": "string",
"example": "TICKET_CLOSED"
}
}
},
"ValidationErrorItem": {
"type": "object",
"title": "ValidationErrorItem",
"required": ["loc", "msg", "type"],
"properties": {
"loc": {
"type": "array",
"items": {
"oneOf": [
{ "type": "string" },
{ "type": "integer" }
]
}
},
"msg": {
"type": "string"
},
"type": {
"type": "string"
}
}
},
"HTTPValidationError": {
"type": "object",
"title": "HTTPValidationError",
"required": ["detail"],
"properties": {
"detail": {
"type": "array",
"items": {
"$ref": "#/components/schemas/ValidationErrorItem"
}
}
}
}
}
}
}
===END_CONTRACT===