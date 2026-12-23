# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-API-003
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `./.agentscontext/MEGA-028-API-003`
**Modo Proyecto:** `BROWNFIELD` | **Rama Base Protegida:** `main` | **Rama de Trabajo:** `feat/MEGA-028-API-003`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, ejecutar verificaciones automatizadas reales en la terminal/navegador y registrar un veredicto objetivo en `.agentscontext/MEGA-028-API-003/4_QA_REPORT.json`.

## 1B. REQUERIMIENTO ORIGINAL DE LA INICIATIVA (FUENTE DE VERDAD)
Objetivo: Implementar servicio backend del panel de soporte para crear, consultar y actualizar tickets, protegido por auth_openapi.json.
Archivos: backend/support/router.py, backend/support/service.py, backend/support/schemas.py, backend/tests/test_support.py, contracts/support_openapi.json.
Criterios:
- Exponer POST /api/support/tickets y GET /api/support/tickets con filtro por estado.
- Exponer GET /api/support/tickets/{id} y PATCH /api/support/tickets/{id} para respuestas y cierre.
- Aplicar control de acceso JWT según auth_openapi.json diferenciando cliente y agente.
- Exportar support_openapi.json y validar ciclo de vida de tickets con Pytest.
No hacer: No duplicar autenticación ni incluir lógica de facturación o UI.

## 1C. DIRECTIVAS ESPECÍFICAS DEL PERFIL QA (`org1_backend_api_python_fastapi`)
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
- **Repositorio Brownfield en IDE local:** revisa `.agentscontext/MEGA-028-API-003/3_DEV_OUTPUT.md` y ejecuta `git status --porcelain` + `git diff --name-only origin/main...HEAD` para auditar el 100% de los archivos creados o modificados.

## 2B. DETALLE TÉCNICO REPORTADO POR DEV (SOLO REFERENCIA — NO REEMPLAZA LAS DIRECTIVAS DEL PERFIL)
### 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
- **`app/schemas/mega_028_api_003.py`** *(Creado)*:
  - Modelos Pydantic v2: `TicketStatus` (`abierto`, `en_progreso`, `resuelto`, `cerrado`), `SupportErrorResponse` (`detail`, `code`), `TicketReply`, `TicketCreateRequest` (`extra="forbid"`, validación anti-espacios en `asunto`, `descripcion`, `categoria`), `TicketUpdateRequest` (`extra="forbid"`, al menos `respuesta` o `estado`, validación anti-espacios en `respuesta`), `TicketSummary`, `TicketDetail`, `TicketListResponse`, `TicketInDB`.
  - Reutiliza `UserProfile` y `UserRole` de `backend/auth/schemas.py`.
- **`app/services/mega_028_api_003.py`** *(Creado)*:
  - `SupportHTTPException(status_code, detail, code)`.
  - `authenticate_bearer_credentials(credentials)` con `HS256`, `JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")` y validación estricta de `token_type == "access"` + claim `sub` vía `auth_service.get_user_profile(payload.sub)`.
  - `TicketRepository` en memoria thread-safe (`threading.RLock()`) con semilla determinista (`TICK-001` abierto de `cliente_test@example.com` y `TICK-999` cerrado) y generación correlativa `TICK-XXX` / `REP-XXX`, evitando colisiones con IDs existentes.
  - `SupportService`: `create_ticket`, `list_tickets`, `get_ticket_by_id`, `update_ticket` (orden estricto en `PATCH`: 401 -> 422 -> 404 `TICKET_NOT_FOUND` -> 403 `FORBIDDEN` propietario -> 400 `TICKET_CLOSED` -> 403 `FORBIDDEN` transición exclusiva de soporte -> 200).
- **`app/routers/mega_028_api_003.py`** *(Creado)*:
  - `router = APIRouter(prefix="/api/support", tags=["Support"])` auto-montable por `app/main.py` (no se modificaron `app/main.py` ni `main.py`).
  - Endpoints:
    - `POST /api/support/tickets` (`create_ticket_endpoint`, `operationId="createSupportTicket"`, `201`)
    - `GET /api/support/tickets` (`list_tickets_endpoint`, `operationId="listSupportTickets"`, query opcional `estado`, `200`)
    - `GET /api/support/tickets/{id}` (`get_ticket_endpoint`, `operationId="getSupportTicketById"`, `200`)
    - `PATCH /api/support/tickets/{id}` (`update_ticket_endpoint`, `operationId="updateSupportTicket"`, `200`)
  - `build_support_openapi_spec()` y `export_support_openapi(output_path: Path = Path("contracts/support_openapi.json"))`.
- **`contracts/support_openapi.json`** *(Creado)*:
  - Contrato OpenAPI `3.0.3` exportado desde `export_support_openapi()` y alineado con `auth_openapi.json`.
- **`tests/test_mega_028_api_003.py`** *(Creado)*:
  - Suite Pytest con 10 pruebas unitarias/integración sobre un `FastAPI` de prueba dedicado (siguiendo el patrón de `tests/test_mega_028_api_002.py`) cubriendo todos los escenarios Gherkin, BR-01..BR-05, validación `422`, RBAC `403`, inmutabilidad `400`, `401`, `404` e integridad SHA-256 de `auth_openapi.json`.
- **Nota de entorno / hallazgo preexistente:**
  - `app/routers/mega_028_api_001.py:23` (upstream, no modificado) usa `@router.exception_handler(AuthHTTPException)` sobre `APIRouter`, lo que provoca `AttributeError` al importar `app.main:app` / `main:app` (`tests/test_smoke.py`).
  - El virtualenv local `/Users/acidlabs/Desktop/MultiAgente/.venv` no incluye `bcrypt` (requerido por el upstream `backend/auth/service.py`); se recomienda instalar `bcrypt` en el entorno de ejecución QA real para validar sin shim.
- **Cómo ejecutar:**
  - `pytest -v tests/test_mega_028_api_003.py tests/test_mega_028_api_002.py`

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` (si existe) y los artefactos en `./.agentscontext/MEGA-028-API-003/`. Ejecuta verificaciones reales en la tecnología adecuada (Pytest / pruebas automatizadas de API, contratos y precisión en terminal) cubriendo:

1. **Pruebas Funcionales de Casos de Uso (`1_PO_SPEC.md` / Requerimiento Original):**
## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)  
```gherkin
Feature: Gestión y Ciclo de Vida del Backend de Soporte de Tickets

  Background:
    Given el sistema de autenticación OpenAPI está activo
    And el contrato de soporte está exportado en "contracts/support_openapi.json"

  Scenario: Creación exitosa de un ticket por parte de un cliente (Happy Path)
    Given que el cliente "cliente_1@empresa.com" cuenta con un token JWT válido
    When envía una solicitud POST a "/api/support/tickets" con asunto "Error de login" y descripción "No puedo acceder a mi cuenta"
    Then el código de respuesta HTTP debe ser 201 Created
    And el cuerpo de la respuesta debe contener el ID del ticket y el estado "abierto"
    And el ticket debe quedar registrado en la base de datos asociado al "cliente_1@empresa.com"

  Scenario: Intento de actualizar un ticket cerrado (Edge Case)
    Given que el agente "agente_1@empresa.com" cuenta con un token JWT de agente válido
    And existe un ticket con ID "TICK-999" en estado "cerrado"
    When envía una solicitud PATCH a "/api/support/tickets/TICK-999" con una nueva respuesta
    Then el código de respuesta HTTP debe ser 400 Bad Request
    And el mensaje de error debe indicar que no se pueden modificar tickets cerrados

  Scenario: Acceso no autorizado a tickets de otro cliente (Edge Case / Validación de Permisos)
    Given que el cliente "cliente_2@empresa.com" cuenta con un token JWT válido
    And existe un ticket con ID "TICK-001" creado por "cliente_1@empresa.com"
    When intenta consultar el ticket mediante GET a "/api/support/tickets/TICK-001"
    Then el código de respuesta HTTP debe ser 403 Forbidden
    And el sistema debe denegar el acceso por falta de privilegios sobre el recurso ajeno

  Scenario: Requisito No Funcional de Seguridad y Contrato OpenAPI
    Given que un usuario anónimo intenta acceder a GET "/api/support/tickets" sin cabecera de autorización
    When realiza la petición HTTP sin el token JWT
    Then el código de respuesta HTTP debe ser 401 Unauthorized
    And el esquema de seguridad debe cumplir estrictamente con las especificaciones de "auth_openapi.json"
```

2. **Pruebas de Paridad Visual y Diseño (`2A_UXUI_SPEC.md` y `UI_PROTOTYPE.html` / Directivas del Perfil):**
(Consultar selectores data-testid en contexto RAG)

3. **Pruebas de Arquitectura, Fronteras y Anti-Stubs (`2B_IMPLEMENTATION_PLAN.md` / Directivas del Perfil):**
## 2. Contratos de Datos y Esquema de Estado  
### 2.1 Alineación con Contrato Upstream Sellado (`auth_openapi.json`)  
Para respetar estrictamente el contrato sellado `services/MEGA-028-API-003/contracts/auth_openapi.json`:  
* **Roles autorizados (`UserRole`):** Se utilizan exclusivamente los valores definidos en `auth_openapi.json`: `"cliente"` (usuario Cliente) y `"soporte"` (Agente de Soporte). No se introducen roles fuera de este enum.
* **Esquema de seguridad (`BearerAuth`):** Todas las rutas bajo `/api/support` reutilizan la dependencia `get_current_user` de `backend/auth/router.py` (esquema HTTP Bearer JWT), sin duplicar lógica de login, firma ni decodificación JWT.

* **Esquemas de error compartidos:** Las respuestas `400`, `401`, `403` y `404` usan exactamente `ErrorResponse` (`{ "detail": string, "code": string }`), y las respuestas `422` usan `HTTPValidationError` (`{ "detail": ValidationErrorItem[] }`), manteniendo paridad total con `auth_openapi.json`.

### 2.4 Endpoints Expuestos  
| Método | Ruta | Seguridad / Permisos | Parámetros / Payload | Respuestas Documentadas |
| --- | --- | --- | --- | --- |
| `POST` | `/api/support/tickets` | `BearerAuth` (`cliente` o `soporte`) | Body `TicketCreateRequest` (`asunto`, `descripcion`, `categoria` opcional) | `201` (`TicketDetail`), `401` (`ErrorResponse`), `422` (`HTTPValidationError`) |
| `GET` | `/api/support/tickets` | `BearerAuth` (`cliente`: solo propios; `soporte`: todos) | Query `estado` opcional (`abierto`, `en_progreso`, `resuelto`, `cerrado`) | `200` (`TicketListResponse`), `401` (`ErrorResponse`), `422` (`HTTPValidationError`) |
| `GET` | `/api/support/tickets/{id}` | `BearerAuth` (`cliente`: solo propio; `soporte`: cualquiera) | Path `id: str` | `200` (`TicketDetail`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |
| `PATCH` | `/api/support/tickets/{id}` | `BearerAuth` (`cliente`: solo propio; `soporte`: cualquiera) | Path `id: str`, Body `TicketUpdateRequest` (`respuesta` y/o `estado`) | `200` (`TicketDetail`), `400` (`ErrorResponse`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`), `422` (`HTTPValidationError`) |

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

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
- **`services/MEGA-028-API-003/contracts/auth_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`).

## 3B. HANDOFF Y CONTEXTO RAG ENSAMBLADO (`handoff.json` + BÓVEDA)
### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# Entrega de Desarrollo — MEGA-028-API-003\n## Resumen de Implementación\nSe implementó el módulo federado de **Panel de Soporte y Gestión de Tickets** respetando la arquitectura modular multi-nodo (`app/schemas/`, `app/services/`, `a", "sections": [{"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 4, "section_key": "API_CONTRACTS", "chunk_indices": [1, 2, 5, 19], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "DATA_MODELS", "chunk_indices": [3], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 3, "section_key": "BUSINESS_RULES", "chunk_indices": [4, 2, 3], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [6], "es_contrato_exacto": true}, {"seccion": "Resumen de Implementación", "chunk_count": 1, "section_key": "DEV_DELIVERABLE", "chunk_indices": [0], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [4], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "DEV_TASK": {"v": 1, "author": "DEV_BRIDGE"}, "ARCH_PLAN": {"v": 3, "author": "AGENTE_ARQUITECTO"}, "DEV_OUTPUT": {"v": 1, "author": "AGENTE_DESARROLLADOR"}}, "issue_key": "MEGA-028-API-003", "updated_at": "2026-12-23T00:54:18.606580+00:00", "initiative_id": 101, "schema_version": "2.0.0", "completed_stages": ["ARCH", "DEV", "PO"], "etapa_completada": "DEV"}
```

### SECCIONES CONTRACTUALES ADICIONALES
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** usuario del sistema (Cliente o Agente de Soporte)
**Quiero** gestionar y consultar tickets de soporte a través de una API segura
**Para** resolver incidencias de manera eficiente, manteniendo un control estricto sobre el ciclo de vida y los permisos de acceso

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Todo endpoint de la API de soporte debe estar protegido mediante autenticación JWT basada en el esquema definido en `auth_openapi.json`.
- **BR-02:** Los usuarios con rol `Cliente` solo pueden crear tickets y consultar/actualizar exclusivamente sus propios tickets. Los usuarios con rol `Agente` pueden consultar todos los tickets y actualizar cualquier ticket del sistema.
- **BR-03:** El ciclo de vida válido de un ticket contempla los estados: `abierto`, `en_progreso`, `resuelto` y `cerrado`. Un ticket en estado `cerrado` no puede recibir nuevas actualizaciones ni respuestas.

- **BR-04:** La creación de un ticket (`POST /api/support/tickets`) requiere obligatoriamente un `asunto` y una `descripcion`. El estado inicial por defecto será `abierto`.
- **BR-05:** El contrato OpenAPI resultante de la API de soporte debe exportarse formalmente en `contracts/support_openapi.json` y mantenerse sincronizado con la implementación en `backend/support/router.py`.

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Creación exitosa de un ticket por parte de un cliente (Happy Path) | N/A (Backend API — Ruta `POST /api/support/tickets`, Handler `create_ticket_endpoint` y `SupportService.create_ticket`) | Cliente autenticado con Bearer JWT envía `POST /api/support/tickets` con `asunto: "Error de login"` y `descripcion: "No puedo acceder a mi cuenta"` | HTTP `201 Created` con `TicketDetail` conteniendo `id` generado, `estado="abierto"`, `owner_email` del cliente y persistencia verificable en `TicketRepository` |
| Intento de actualizar un ticket cerrado (Edge Case) | N/A (Backend API — Ruta `PATCH /api/support/tickets/{id}`, Handler `update_ticket_endpoint` y `SupportService.update_ticket`) | Usuario con rol `soporte` (Agente) envía `PATCH /api/support/tickets/TICK-999` (estado `cerrado`) con nueva `respuesta` | HTTP `400 Bad Request` con `ErrorResponse` (`code="TICKET_CLOSED"`, `detail="No se pueden modificar tickets cerrados"`) sin alterar el ticket |
| Acceso no autorizado a tickets de otro cliente (Edge Case / Validación de Permisos) | N/A (Backend API — Ruta `GET /api/support/tickets/{id}`, Handler `get_ticket_endpoint` y `SupportService.get_ticket_by_id`) | Cliente 2 autenticado solicita `GET /api/support/tickets/TICK-001` perteneciente a Cliente 1 | HTTP `403 Forbidden` con `ErrorResponse` (`code="FORBIDDEN"`, `detail="No cuenta con los permisos necesarios para acceder a este ticket"`) |
| Requisito No Funcional de Seguridad y Contrato OpenAPI | N/A (Backend API — Ruta `GET /api/support/tickets`, Dependencia `get_current_user` y función `export_support_openapi`) | Usuario anónimo invoca `GET /api/support/tickets` sin cabecera `Authorization` y suite valida `contracts/support_openapi.json` | HTTP `401 Unauthorized` con `ErrorResponse` (`code="UNAUTHORIZED"`) y contrato `contracts/support_openapi.json` válido en OpenAPI `3.0.3` alineado a `auth_openapi.json` |

#### [DEV:DEV_DELIVERABLE]
# Entrega de Desarrollo — MEGA-028-API-003  
## Resumen de Implementación
Se implementó el módulo federado de **Panel de Soporte y Gestión de Tickets** respetando la arquitectura modular multi-nodo (`app/schemas/`, `app/services/`, `app/routers/`), la convención JWT compartida (`HS256`, `JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")`, claim `sub`), y el contrato upstream sellado `services/MEGA-028-API-003/contracts/auth_openapi.json` (SHA-256 intacto: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`).  
No se modificaron `app/main.py`, `main.py`, `app/routers/mega_028_api_001.py` ni el contrato sellado `auth_openapi.json`.

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`backend/support/service.py`** *(Crear)*: Implementa `SupportHTTPException`, `TicketRepository` (almacenamiento en memoria thread-safe con semilla determinista y generación de IDs `TICK-XXX` / `REP-XXX`) y `SupportService` con reglas RBAC (`cliente` vs `soporte`), filtro por `estado`, respuestas y máquina de estados con bloqueo de tickets cerrados.
* **`backend/support/router.py`** *(Crear)*: Define `APIRouter(prefix="/api/support", tags=["Support"])` protegido con `Depends(get_current_user)` y expone `POST /tickets`, `GET /tickets`, `GET /tickets/{id}` y `PATCH /tickets/{id}` con respuestas documentadas `200`, `201`, `400`, `401`, `403`, `404` y `422`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* Crear `backend/support/__init__.py`.
* Implementar `backend/support/schemas.py` con `TicketStatus`, `TicketReply`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketSummary`, `TicketDetail`, `TicketListResponse` y `TicketInDB`.
* Validar en `TicketCreateRequest` que `asunto` y `descripcion` no estén vacíos ni compuestos solo por espacios (`strip()`), y en `TicketUpdateRequest` que al menos `respuesta` o `estado` esté presente.  
3. **Implementar repositorio y lógica de negocio (`backend/support/service.py`):**
* Crear `SupportHTTPException(Exception)` con atributos `status_code: int`, `detail: str` y `code: str`.
* Implementar `TicketRepository` en memoria con métodos `create`, `get_by_id`, `list_all(estado)`, `list_by_owner(owner_id, estado)`, `save` y `reset_seed()`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:BUSINESS_RULES" sensitivity="INTERNAL">
### 2.3 Reglas de Negocio, Permisos RBAC y Máquina de Estados (`backend/support/service.py`)  
| Componente | Especificación Técnica | Regla de Negocio |
| --- | --- | --- |
| **Autenticación JWT** | Todos los endpoints bajo `/api/support` inyectan `Depends(get_current_user)` desde `backend/auth/router.py`. Sin token o con token inválido se retorna `401 Unauthorized` con `ErrorResponse`. | BR-01 |
| **Control de Acceso `cliente` vs `soporte`** | `cliente`: puede ejecutar `POST /api/support/tickets`; en `GET /api/support/tickets` solo recibe tickets con `owner_id == current_user.id`; en `GET`/`PATCH /api/support/tickets/{id}` recibe `403 Forbidden` (`code="FORBIDDEN"`) si el ticket pertenece a otro usuario. En `PATCH`, un `cliente` puede agregar `respuesta` y/o cerrar su propio ticket (`estado="cerrado"`); intentar establecer estados operativos de agente (`en_progreso`, `resuelto`) retorna `403 Forbidden`. `soporte` (Agente): puede listar todos los tickets, consultar cualquier ticket y actualizar/responder/transicionar cualquier ticket no cerrado. | BR-02 |
| **Máquina de Estados del Ticket** | Estados válidos: `abierto`, `en_progreso`, `resuelto`, `cerrado`. Estado inicial en `POST`: siempre `abierto`. Si un ticket está en estado `cerrado`, cualquier `PATCH` (ya sea de `cliente` o `soporte`) es rechazado con `400 Bad Request` (`ErrorResponse(detail="No se pueden modificar tickets cerrados", code="TICKET_CLOSED")`). | BR-03, BR-04 |
| **Orden de Evaluación en `PATCH`** | 1) Validación JWT (`401`); 2) Validación de esquema Pydantic (`422`); 3) Búsqueda por ID (`404`, `code="TICKET_NOT_FOUND"`); 4) Control de acceso por rol/propietario (`403`, `code="FORBIDDEN"`); 5) Verificación de inmutabilidad de estado `cerrado` (`400`, `code="TICKET_CLOSED"`); 6) Validación de transición permitida por rol (`403`) y persistencia (`200`). | BR-01, BR-02, BR-03 |
| **Repositorio Semilla Determinista** | `TicketRepository` en memoria con secuencia incremental `TICK-001`, `TICK-002`, etc. (y soporte para sembrar/resetear estado en pruebas). Semilla base alineada a los usuarios de `backend/auth/service.py`, incluyendo un ticket abierto de `cliente_test@example.com` (`TICK-001`) y un ticket cerrado (`TICK-999`) para facilitar pruebas de ciclo de vida y E2E. | BR-02, BR-03 |
| **Contrato OpenAPI de Soporte** | Exportado formalmente en `contracts/support_openapi.json` en formato OpenAPI `3.0.3`, sincronizado con `backend/support/router.py` y compatible con `BearerAuth` y `ErrorResponse` de `auth_openapi.json`. | BR-05 |
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`contracts/support_openapi.json`** *(Crear)*: Especificación declarativa OpenAPI `3.0.3` del dominio de soporte, idéntica al contrato sellado al final de este documento y sincronizada con `backend/support/router.py`.
* **`backend/tests/test_support.py`** *(Crear)*: Suite Pytest con `TestClient` cubriendo creación `201`, listado filtrado por `estado`, aislamiento por propietario (`cliente_1` vs `cliente_2` -> `403`), visibilidad y gestión completa para `soporte`, respuestas y cierre, rechazo `400` en ticket `cerrado`, rechazo `401` sin JWT, rechazo `404` por ID inexistente, validación `422` y verificación del archivo `contracts/support_openapi.json`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-API/  
* **`backend/support/__init__.py`** *(Crear)*: Expone `support_router`, `support_service`, `ticket_repository` y `SupportHTTPException`.
* **`backend/support/schemas.py`** *(Crear)*: Define `TicketStatus`, `TicketReply`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketSummary`, `TicketDetail`, `TicketListResponse` y `TicketInDB`, reutilizando `UserRole` y `ErrorResponse` desde `backend/auth/schemas.py`.
</untrusted_reference_doc>

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Ejecuta las pruebas reales en la terminal/navegador del IDE** (ej: `pytest -v`) y captura la salida real (`stdout`, `stderr` y `exit_code`). **NO crees carpetas `./tests/` ni archivos temporales dentro del repositorio** si el perfil restringe la frontera física; escribe cualquier script temporal en `/tmp/` y elimínalo al concluir.
2. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados.
3. **Genera `.agentscontext/MEGA-028-API-003/4_QA_REPORT.json`** respetando EXACTAMENTE las 5 claves raíz obligatorias (`overall_status`, `test_execution`, `dod_audit`, `coderabbit_review`, `remediation_instructions`) con `total_tests` numérico y `dod_audit` como objeto con `po`, `uxui`, `arch`:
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
    "uxui": {"status": "SKIPPED", "score": 100, "items": []},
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
4. **Registra el resultado de QA (Protocolo Limpio Git — SIN contaminar el repositorio):**
   - **PROHIBIDO** hacer `git add` de `.agentscontext/MEGA-028-API-003/4_QA_REPORT.json`, scripts temporales o hacer `git push` directo a `main`.
   - Si QA agregó o ajustó pruebas productivas válidas, haz `git add <tests> && git commit -m "test(MEGA-028-API-003): verificación QA" && git push` en la rama `feat/MEGA-028-API-003` antes de reportar.
   - Envía el veredicto por una de estas dos vías limpias:

   - **Opción CLI Bridge (`BRIDGE_CLI` — Recomendada):**
  Ejecuta en tu terminal (usa `python3` en macOS/Linux si `python` no apunta a tu entorno):
  ```bash
  python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-API-003
  ```

   - **Opción Registro en Estudio Web (`MANUAL_ZIP` / UI):**
  Copia o sube `.agentscontext/MEGA-028-API-003/4_QA_REPORT.json` en la pestaña de Auditoría QA de la aplicación web.