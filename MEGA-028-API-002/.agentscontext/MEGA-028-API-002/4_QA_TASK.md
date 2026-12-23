# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-API-002
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `./.agentscontext/MEGA-028-API-002`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, ejecutar verificaciones automatizadas reales en la terminal/navegador y registrar un veredicto objetivo en `.agentscontext/MEGA-028-API-002/4_QA_REPORT.json`.

## 1B. REQUERIMIENTO ORIGINAL DE LA INICIATIVA (FUENTE DE VERDAD)
Objetivo: Implementar servicio backend de consulta de facturas con filtros y descarga de comprobantes PDF, protegido por auth_openapi.json.
Archivos: backend/invoices/router.py, backend/invoices/service.py, backend/invoices/pdf_generator.py, backend/tests/test_invoices.py, contracts/invoices_openapi.json.
Criterios:
- Exponer GET /api/invoices con filtros por rango de fechas, estado y paginación.
- Exponer GET /api/invoices/{id} y GET /api/invoices/{id}/receipt devolviendo PDF descargable.
- Restringir acceso al titular autenticado validando JWT según auth_openapi.json.
- Exportar invoices_openapi.json y validar consultas y descargas con Pytest.
No hacer: No implementar vistas frontend ni gestión de tickets de soporte.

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
- `PROJECT_CONTEXT.md` (692 bytes)
- `app/__init__.py` (0 bytes)
- `app/main.py` (954 bytes) -> Funciones: _auto_mount_routers, health_check
- `app/routers/__init__.py` (0 bytes)
- `app/routers/mega_028_api_001.py` (1755 bytes) -> Funciones: auth_exception_handler, validation_exception_handler, export_auth_openapi, read_root, health_check
- `app/routers/mega_028_api_002.py` (19451 bytes) -> Funciones: _error_response, list_invoices_endpoint, get_invoice_detail_endpoint, download_invoice_receipt_endpoint, build_invoices_openapi_spec
- `app/schemas/__init__.py` (431 bytes)
- `app/schemas/mega_028_api_002.py` (2461 bytes)
- `app/services/__init__.py` (449 bytes)
- `app/services/mega_028_api_002.py` (13713 bytes) -> Funciones: __init__, authenticate_bearer_credentials, _escape_pdf_text, generate_receipt_pdf, __init__
- `backend/__init__.py` (1 bytes)
- `backend/auth/__init__.py` (322 bytes)
- `backend/auth/router.py` (3438 bytes) -> Funciones: get_current_user, require_roles, _role_guard, login_endpoint, refresh_endpoint
- `backend/auth/schemas.py` (1475 bytes)
- `backend/auth/service.py` (6183 bytes) -> Funciones: __init__, hash_password, verify_password, __init__, _seed_default_users
- `backend/invoices/__init__.py` (270 bytes)
- `backend/invoices/pdf_generator.py` (137 bytes)
- `backend/invoices/router.py` (214 bytes)
- `backend/invoices/schemas.py` (442 bytes)
- `backend/invoices/service.py` (249 bytes)
- `backend/tests/__init__.py` (1 bytes)
- `backend/tests/test_auth.py` (5640 bytes) -> Funciones: _login, test_login_and_get_me_cliente_happy_path, test_login_soporte_and_access_support_only, test_repository_uses_bcrypt_hashing, test_login_invalid_credentials_returns_401
- `backend/tests/test_invoices.py` (499 bytes)
- `contracts/.contracts_manifest.json` (441 bytes)
- `contracts/auth_openapi.json` (11563 bytes)
- `contracts/invoices_openapi.json` (10696 bytes)
- `main.py` (39 bytes)
- `pytest.ini` (122 bytes)
- `services/MEGA-028-API-002/contracts/.contracts_manifest.json` (441 bytes)
- `services/MEGA-028-API-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-API-003/contracts/.contracts_manifest.json` (441 bytes)
- `services/MEGA-028-API-003/contracts/auth_openapi.json` (11563 bytes)
- `tests/conftest.py` (85 bytes)
- `tests/test_mega_028_api_002.py` (8139 bytes) -> Funciones: _auth_exc_handler, _val_exc_handler, _login, _auth_headers, test_list_invoices_filtered_and_paginated_happy_path
- `tests/test_smoke.py` (545 bytes) -> Funciones: test_app_boot_and_openapi_smoke

## 2B. DETALLE TÉCNICO REPORTADO POR DEV (SOLO REFERENCIA — NO REEMPLAZA LAS DIRECTIVAS DEL PERFIL)
### 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
- **Arquitectura Modular Multi-Nodo (`app/`):**
  - `app/schemas/__init__.py` y `app/schemas/mega_028_api_002.py`: Modelos Pydantic v2 (`InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse`, `InvoiceInDB`) y re-exportación de `ErrorResponse` y `UserProfile` desde `backend.auth.schemas`.
  - `app/services/__init__.py` y `app/services/mega_028_api_002.py`: `InvoiceHTTPException`, `authenticate_bearer_credentials` (JWT `HS256` con `os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")` y claim `sub`), `_escape_pdf_text`, `generate_receipt_pdf` (generador binario PDF 1.4 puro en memoria con `xref` y `%%EOF`), `InvoiceRepository` (datos semilla deterministas: IDs `1001`, `1002`, `1003`, `1004` para `cliente_test@example.com` y `2001` para `soporte_test@example.com`), `InvoiceService` (`list_invoices`, `get_invoice_for_owner`, `get_receipt_pdf`) e instancia `invoice_service`.
  - `app/routers/mega_028_api_002.py`: Router FastAPI `router = APIRouter(prefix="/api/invoices", tags=["Invoices"])` con endpoints:
    - `GET /api/invoices` (`list_invoices_endpoint`)
    - `GET /api/invoices/{id}` (`get_invoice_detail_endpoint`)
    - `GET /api/invoices/{id}/receipt` (`download_invoice_receipt_endpoint`)
    - `build_invoices_openapi_spec()` y `export_invoices_openapi(output_path)`
- **Capa de Compatibilidad con el Plan de Arquitectura (`backend/invoices/`):**
  - `backend/invoices/__init__.py`
  - `backend/invoices/schemas.py`
  - `backend/invoices/pdf_generator.py`
  - `backend/invoices/service.py`
  - `backend/invoices/router.py`
- **Contrato OpenAPI de Facturación:**
  - `contracts/invoices_openapi.json` (OpenAPI `3.0.3`, `BearerAuth`, rutas `/api/invoices*`, códigos `200`, `401`, `403`, `404`, `422`, media type `application/pdf` `format: binary` y header `Content-Disposition`).
- **Suites de Pruebas Automatizadas:**
  - `tests/test_mega_028_api_002.py`
  - `backend/tests/test_invoices.py`
- **Archivos Protegidos (NO modificados):**
  - `app/main.py` y `main.py` (intactos según regla de arquitectura multi-nodo).
  - `contracts/auth_openapi.json` y `services/MEGA-028-API-002/contracts/auth_openapi.json` (SHA-256 intacto: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`).
- **Nota de Entorno / Bloqueo Upstream Preexistente:**
  - Al importar `main` / `app.main`, el archivo preexistente `app/routers/mega_028_api_001.py` lanza `AttributeError: 'APIRouter' object has no attribute 'exception_handler'`. No fue modificado por estar fuera del alcance de `MEGA-028-API-002`. Las pruebas de `MEGA-028-API-002` montan `auth_router` e `invoices_router` en una instancia FastAPI dedicada.
  - **Ejecución:** `../MEGA-028-API-001/.venv/bin/pytest -v tests/test_mega_028_api_002.py backend/tests/test_invoices.py`

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` (si existe) y los artefactos en `./.agentscontext/MEGA-028-API-002/`. Ejecuta verificaciones reales en la tecnología adecuada (Pytest / pruebas automatizadas de API, contratos y precisión en terminal) cubriendo:

1. **Pruebas Funcionales de Casos de Uso (`1_PO_SPEC.md` / Requerimiento Original):**
## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)  
```gherkin
Feature: Consulta de facturas y descarga de comprobantes PDF
  Como sistema backend de facturación
  Quiero procesar solicitudes seguras de consulta y descarga
  Para garantizar el acceso exclusivo del titular a su información financiera

  Scenario: Consulta exitosa de facturas con filtros y paginación (Happy Path)
    Given que el usuario está autenticado con un token JWT válido
    When realiza una solicitud GET a "/api/invoices" con los parámetros "page=1", "limit=10", "status=PAID" y rango de fechas "2023-01-01" a "2023-12-31"
    Then el sistema responde con un código de estado HTTP 200 OK
    And el cuerpo de la respuesta contiene una lista paginada de facturas que cumplen estrictamente con los filtros aplicados y pertenecen al usuario titular

  Scenario: Intento de consulta sin credenciales de autenticación (Edge Case)
    Given que el usuario no proporciona un token JWT en la cabecera de la solicitud
    When intenta acceder al endpoint GET "/api/invoices"
    Then el sistema rechaza la petición respondiendo con un código de estado HTTP 401 Unauthorized
    And el cuerpo de la respuesta detalla el fallo de autenticación según auth_openapi.json

  Scenario: Intento de descarga de comprobante inexistente (Edge Case)
    Given que el usuario está autenticado con un token JWT válido
    When solicita la descarga del PDF en el endpoint GET "/api/invoices/999999/receipt" donde el ID no existe
    Then el sistema responde con un código de estado HTTP 404 Not Found
    And el cuerpo de la respuesta indica que el recurso de factura no fue encontrado

  Scenario: Verificación de cumplimiento de contrato OpenAPI y accesibilidad de endpoints
    Given que la API de facturación está desplegada y documentada mediante "invoices_openapi.json"
    When un cliente automatizado valida los esquemas de respuesta para consultas y descargas
    Then todas las rutas expuestas deben cumplir estrictamente con los tipos de datos, códigos de error y cabeceras de seguridad definidas en la especificación
    And la respuesta del comprobante PDF debe incluir obligatoriamente el header "Content-Type: application/pdf" y "Content-Disposition: attachment"
```

2. **Pruebas de Paridad Visual y Diseño (`2A_UXUI_SPEC.md` y `UI_PROTOTYPE.html` / Directivas del Perfil):**
(Consultar selectores data-testid en contexto RAG)

3. **Pruebas de Arquitectura, Fronteras y Anti-Stubs (`2B_IMPLEMENTATION_PLAN.md` / Directivas del Perfil):**
### 2.3 Endpoints Expuestos  
| Método | Ruta | Seguridad | Parámetros | Respuestas Documentadas |
| --- | --- | --- | --- | --- |
| `GET` | `/api/invoices` | `BearerAuth` | `page` (default `1`), `limit` (default `10`), `status` (opcional), `start_date` (opcional, `YYYY-MM-DD`), `end_date` (opcional, `YYYY-MM-DD`) | `200` (`PaginatedInvoiceResponse`), `401` (`ErrorResponse`), `422` (`ErrorResponse`) |
| `GET` | `/api/invoices/{id}` | `BearerAuth` + validación `owner_id` | Path `id: str` | `200` (`InvoiceDetail`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |
| `GET` | `/api/invoices/{id}/receipt` | `BearerAuth` + validación `owner_id` | Path `id: str` | `200` (`application/pdf` binario + header `Content-Disposition`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
- **`services/MEGA-028-API-002/contracts/auth_openapi.json`** (OPENAPI_3_1 v1.0.0): Validar conformidad estricta. Prohibido relajar o modificar tipos de datos del contrato canónico (SHA-256 esperado: `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`).

## 3B. HANDOFF Y CONTEXTO RAG ENSAMBLADO (`handoff.json` + BÓVEDA)
### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# Entrega de Desarrollo — MEGA-028-API-002\n## Resumen Técnico", "sections": [{"seccion": "1. Diagrama de Secuencia (Mermaid.js)", "chunk_count": 24, "section_key": "GENERAL", "chunk_indices": [0, 2, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 0, 1, 3, 4, 0, 1], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "DATA_MODELS", "chunk_indices": [1], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 2, "section_key": "API_CONTRACTS", "chunk_indices": [3, 2], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [4], "es_contrato_exacto": true}, {"seccion": "3. Reglas de Negocio (Business Rules)", "chunk_count": 2, "section_key": "BUSINESS_RULES", "chunk_indices": [3, 4], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [5], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "DEV_TASK": {"v": 1, "author": "DEV_BRIDGE"}, "ARCH_PLAN": {"v": 3, "author": "HUMANO_MANUAL"}, "DEV_OUTPUT": {"v": 1, "author": "AGENTE_DESARROLLADOR"}}, "issue_key": "MEGA-028-API-002", "updated_at": "2026-12-23T00:36:42.398323+00:00", "initiative_id": 100, "schema_version": "2.0.0", "completed_stages": ["ARCH", "DEV", "PO"], "etapa_completada": "DEV"}
```

### SECCIONES CONTRACTUALES ADICIONALES
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** cliente titular autenticado en la plataforma
**Quiero** consultar mi historial de facturas mediante filtros avanzados y descargar los comprobantes en formato PDF
**Para** llevar un control contable preciso y respaldar mis transacciones de manera oportuna y legal  
---

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Todo endpoint bajo el prefijo `/api/invoices` requiere obligatoriamente un token JWT válido y activo en el header `Authorization: Bearer <token>`, validado según las especificaciones de `auth_openapi.json`.
- **BR-02:** Los usuarios autenticados únicamente pueden consultar y descargar facturas que pertenezcan estrictamente a su propio ID de titular (`owner_id`). Intentar acceder a facturas de terceros debe retornar un error `403 Forbidden`.

- **BR-03:** El endpoint de listado (`GET /api/invoices`) debe aplicar de manera simultánea los filtros opcionales de rango de fechas (`start_date`, `end_date`), estado de la factura (`status`) y soportar paginación obligatoria mediante los parámetros `page` y `limit` (con valores por defecto definidos en el contrato).
- **BR-04:** El servicio de descarga de comprobantes (`GET /api/invoices/{id}/receipt`) debe generar y retornar un archivo binario con cabeceras HTTP correctas (`Content-Type: application/pdf` y `Content-Disposition: attachment; filename="factura_{id}.pdf"`).
- **BR-05:** Si se solicita una factura cuyo identificador `{id}` no existe en el sistema, el backend debe retornar un código de error `404 Not Found`.  
---

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Consulta exitosa de facturas con filtros y paginación (Happy Path) | N/A (Backend API — Ruta `GET /api/invoices`, Handler `list_invoices_endpoint` y `InvoiceService.list_invoices`) | Envío de `GET /api/invoices?page=1&limit=10&status=PAID&start_date=2023-01-01&end_date=2023-12-31` con header `Authorization: Bearer {access_token}` de `cliente_test@example.com` | HTTP `200 OK` con `PaginatedInvoiceResponse` (`items` y `pagination`); todas las facturas retornadas tienen `owner_id == current_user.id`, `status == "PAID"` y `issue_date` dentro de `2023-01-01`..`2023-12-31` |
| Intento de consulta sin credenciales de autenticación (Edge Case) | N/A (Backend API — Ruta `GET /api/invoices`, Dependencia `get_current_user` de `backend/auth/router.py`) | Envío de `GET /api/invoices` sin header `Authorization` (o con Bearer token inválido/expirado) | HTTP `401 Unauthorized` con cuerpo `ErrorResponse` (`detail`, `code`, `status_code=401`) conforme a `contracts/auth_openapi.json` |
| Intento de descarga de comprobante inexistente (Edge Case) | N/A (Backend API — Ruta `GET /api/invoices/{id}/receipt`, Handler `download_invoice_receipt_endpoint` y `InvoiceService.get_invoice_for_owner`) | Envío de `GET /api/invoices/999999/receipt` con token JWT válido | HTTP `404 Not Found` con cuerpo `ErrorResponse` (`code="INVOICE_NOT_FOUND"`, `status_code=404`) indicando que la factura no fue encontrada |
| Aislamiento de facturas entre titulares (BR-02) | N/A (Backend API — Rutas `GET /api/invoices/{id}` y `GET /api/invoices/{id}/receipt`, Método `InvoiceService.get_invoice_for_owner`) | Usuario `cliente_test@example.com` autenticado solicita detalle o PDF de factura `"2001"` perteneciente a otro titular (`soporte_test@example.com`) | HTTP `403 Forbidden` con cuerpo `ErrorResponse` (`code="FORBIDDEN_INVOICE_ACCESS"`, `status_code=403`) |
| Verificación de cumplimiento de contrato OpenAPI y accesibilidad de endpoints | N/A (Backend API — Artefacto `contracts/invoices_openapi.json`, Función `export_invoices_openapi` y `ReceiptPDFGenerator.generate_receipt_pdf`) | Lectura/validación de `contracts/invoices_openapi.json` contra `app.openapi()` y solicitud `GET /api/invoices/{id}/receipt` para factura válida del titular | Archivo `contracts/invoices_openapi.json` existe en formato OpenAPI `3.x`, documenta `BearerAuth`, rutas `/api/invoices*`, errores `401`/`403`/`404`/`422` y respuesta `application/pdf`; la descarga real entrega bytes `%PDF-1.4...%%EOF` con `Content-Type: application/pdf` y `Content-Disposition: attachment; filename="factura_{id}.pdf"` |

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* Ejecutar la exportación para crear `contracts/invoices_openapi.json` y verificar que `contracts/auth_openapi.json` permanezca intacto.  
7. **Implementar suite de pruebas (`backend/tests/test_invoices.py`) y validar todo el workspace:**
* Escribir tests Pytest con `TestClient` cubriendo:
* **Happy Path listado filtrado y paginado:** login real vía `POST /api/auth/login` con `cliente_test@example.com`, consulta `GET /api/invoices?page=1&limit=10&status=PAID&start_date=2023-01-01&end_date=2023-12-31`, verificación de `200`, metadatos `pagination`, pertenencia exclusiva al titular y cumplimiento de filtros; prueba adicional de `limit=1&page=2`.
* **Detalle de factura:** `GET /api/invoices/1001` retorna `200` con `items`, `net_amount`, `tax_amount` y `total_amount`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
### 2.2 Esquema de Seguridad, Reglas de Dominio y Estado (`backend/invoices/service.py` y `backend/invoices/pdf_generator.py`)  
| Componente | Especificación Técnica | Regla de Negocio |
| --- | --- | --- |
| **Autenticación JWT (`BearerAuth`)** | Dependencia `Depends(get_current_user)` importada desde `backend/auth/router.py`. Valida cabecera `Authorization: Bearer {token}` y tipo `access` según `contracts/auth_openapi.json`. Ante ausencia o invalidez responde `401 Unauthorized` con `ErrorResponse`. | BR-01 |
| **Aislamiento de Propiedad (`owner_id`)** | En `GET /api/invoices`, el repositorio filtra obligatoriamente por `invoice.owner_id == current_user.id`. En `GET /api/invoices/{id}` y `GET /api/invoices/{id}/receipt`, si la factura existe con `owner_id != current_user.id`, se lanza `InvoiceHTTPException(403, "No tiene permisos para acceder a esta factura", "FORBIDDEN_INVOICE_ACCESS")`. | BR-02 |
| **Filtrado y Paginación Simultáneos** | Parámetros de consulta en `GET /api/invoices`: `start_date: Optional[date]`, `end_date: Optional[date]`, `status: Optional[InvoiceStatus]`, `page: int = Query(1, ge=1)`, `limit: int = Query(10, ge=1, le=100)`. Si `start_date` y `end_date` están presentes y `start_date` es posterior a `end_date`, retornar `422 Unprocessable Entity` con `ErrorResponse`. Ordenamiento determinista por `issue_date` descendente e `id` ascendente antes de aplicar slicing `[(page - 1) * limit : page * limit]`. | BR-03 |
| **Generador de Comprobantes PDF** | `backend/invoices/pdf_generator.py` genera un binario PDF 1.4 válido en Python puro (sin dependencias externas frágiles), con cabecera `%PDF-1.4`, objetos de catálogo/páginas/fuente Helvetica, flujo de contenido con folio (`invoice_number`), titular (`email`), fecha de emisión, estado, detalle de ítems y total, tabla `xref` válida y cierre `%%EOF`. Retornado mediante `Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="factura_{invoice.id}.pdf"'})`. | BR-04 |
| **Manejo de Recursos Inexistentes** | Si `InvoiceRepository.get_by_id(invoice_id)` retorna `None`, lanzar `InvoiceHTTPException(404, f"Factura '{invoice_id}' no encontrada", "INVOICE_NOT_FOUND")` (evaluado antes de la validación de propietario). | BR-05 |
| **Repositorio Semilla Determinista** | `InvoiceRepository` en memoria sincronizado con los `id` reales de los usuarios semilla definidos en `backend/auth/service.py` (obteniendo `owner_id` dinámicamente vía `user_repository.get_by_email(...)` para `cliente_test@example.com` y `soporte_test@example.com`). Incluye facturas en el rango `2023-01-01` a `2023-12-31` con estados `PAID`, `PENDING` y `OVERDUE` para `cliente_test@example.com` (ej. IDs `"1001"`, `"1002"`, `"1003"`, `"1004"`) y al menos una factura perteneciente a otro usuario (ej. ID `"2001"` de `soporte_test@example.com`) para validar `403 Forbidden`. | BR-02, BR-03 |
| **Contrato OpenAPI de Facturación** | Archivo `contracts/invoices_openapi.json` exportado desde la aplicación FastAPI (OpenAPI 3.x), documentando `BearerAuth`, rutas `/api/invoices`, `/api/invoices/{id}` y `/api/invoices/{id}/receipt`, esquemas `PaginatedInvoiceResponse`, `InvoiceDetail`, `ErrorResponse`, códigos `200`, `401`, `403`, `404`, `422`, media type `application/pdf` (`format: binary`) y cabecera `Content-Disposition` en la respuesta `200` de `/receipt`. | BR-04, Criterio OpenAPI |
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-API/  
* **`backend/invoices/__init__.py`** *(Crear)*: Expone `invoices_router`, `invoice_service`, `InvoiceHTTPException` y `generate_receipt_pdf`.
* **`backend/invoices/schemas.py`** *(Crear)*: Define `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse` e `InvoiceInDB`.
* **`backend/invoices/pdf_generator.py`** *(Crear)*: Implementa la generación determinista de comprobantes PDF 1.4 válidos en memoria (`generate_receipt_pdf(invoice: InvoiceDetail, owner_email: str) -> bytes`) con escapado seguro de cadenas PDF y tabla `xref` consistente.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:DEV:GENERAL" sensitivity="INTERNAL">
# Entrega de Desarrollo — MEGA-028-API-002  
## Resumen Técnico
Se implementó el módulo **Backend de Consulta de Facturas y Descarga de Comprobantes PDF** respetando la arquitectura modular multi-nodo (`app/schemas`, `app/services`, `app/routers`), la capa de compatibilidad `backend/invoices/` del plan `2B_IMPLEMENTATION_PLAN.md`, las reglas de negocio BR-01 a BR-05 y la convención JWT compartida (`HS256`, `JWT_SECRET_KEY`, claim `sub`).  
No se modificaron `app/main.py`, `main.py` ni los contratos upstream sellados (`contracts/auth_openapi.json`, `services/MEGA-028-API-002/contracts/auth_openapi.json`).
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`backend/invoices/service.py`** *(Crear)*: Define `InvoiceHTTPException`, `InvoiceRepository` (con dataset semilla vinculado a los `owner_id` reales de `backend/auth/service.py`) e `InvoiceService` (`list_invoices`, `get_invoice_for_owner`, `get_receipt_pdf`).
* **`backend/invoices/router.py`** *(Crear)*: Define `APIRouter(prefix="/api/invoices", tags=["Invoices"])` protegido por `Depends(get_current_user)` con los endpoints `GET /api/invoices`, `GET /api/invoices/{id}` y `GET /api/invoices/{id}/receipt`, anotando explícitamente modelos de respuesta, headers y códigos `200`, `401`, `403`, `404` y `422`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **Recurso inexistente `404 Not Found`:** `GET /api/invoices/999999` y `GET /api/invoices/999999/receipt` retornan `404` con `ErrorResponse`.
* **Validación `422 Unprocessable Entity`:** `start_date=2023-12-31&end_date=2023-01-01` y `page=0` retornan `422`.
* **Contrato OpenAPI:** verificar que `contracts/invoices_openapi.json` existe, es OpenAPI `3.x`, incluye `BearerAuth`, las 3 rutas `/api/invoices*`, los códigos `200`, `401`, `403`, `404`, `422`, `application/pdf` y `Content-Disposition`.  
* Ejecutar `pytest -v` en `sandboxes/MEGA-028-API/` y confirmar que pasan `tests/test_smoke.py`, `backend/tests/test_auth.py` y `backend/tests/test_invoices.py` sin errores.
* Confirmar que no se añadió código de frontend ni de soporte técnico.  
===CONTRACT:invoices_openapi.json===
{
  "openapi": "3.0.3",
  "info": {
    "title": "MEGA-028 API - Módulo de Consulta de Facturas",
    "version": "1.0.0",
    "description": "API protegida por BearerAuth para listado paginado de facturas, consulta de detalle por ID y descarga de comprobante PDF."
  },
  "security": [{ "BearerAuth": [] }],
  "paths": {
    "/api/invoices": {
      "get": {
        "tags": ["Invoices"],
        "summary": "Listar facturas del titular con filtros y paginación",
        "operationId": "list_invoices",
        "security": [{ "BearerAuth": [] }],
        "parameters": [
          { "name": "page", "in": "query", "required": false, "schema": { "type": "integer", "minimum": 1, "default": 1 } },
          { "name": "limit", "in": "query", "required": false, "schema": { "type": "integer", "minimum": 1, "maximum": 100, "default": 10 } },
          { "name": "status", "in": "query", "required": false, "schema": { "$ref": "#/components/schemas/InvoiceStatus" } },
          { "name": "start_date", "in": "query", "required": false, "schema": { "type": "string", "format": "date" } },
          { "name": "end_date", "in": "query", "required": false, "schema": { "type": "string", "format": "date" } }
        ],
        "responses": {
          "200": {
            "description": "Listado paginado de facturas del titular",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/PaginatedInvoiceResponse" } } }
          },
          "401": {
            "description": "No autorizado",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          },
          "422": {
            "description": "Parámetros o rango de fechas inválidos",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          }
        }
      }
    },
    "/api/invoices/{id}": {
      "get": {
        "tags": ["Invoices"],
        "summary": "Obtener detalle de una factura por ID",
        "operationId": "get_invoice_detail",
        "security": [{ "BearerAuth": [] }],
        "parameters": [
          { "name": "id", "in": "path", "required": true, "schema": { "type": "string" } }
        ],
        "responses": {
          "200": {
            "description": "Detalle de la factura",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/InvoiceDetail" } } }
          },
          "401": {
            "description": "No autorizado",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          },
          "403": {
            "description": "La factura pertenece a otro titular",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          },
          "404": {
            "description": "Factura no encontrada",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          }
        }
      }
    },
    "/api/invoices/{id}/receipt": {
      "get": {
        "tags": ["Invoices"],
        "summary": "Descargar comprobante PDF de una factura",
        "operationId": "download_invoice_receipt",
        "security": [{ "BearerAuth": [] }],
        "parameters": [
          { "name": "id", "in": "path", "required": true, "schema": { "type": "string" } }
        ],
        "responses": {
          "200": {
            "description": "Comprobante PDF descargable",
            "headers": {
              "Content-Disposition": {
                "description": "attachment; filename=\"factura_{id}.pdf\"",
                "schema": { "type": "string" }
              }
            },
            "content": { "application/pdf": { "schema": { "type": "string", "format": "binary" } } }
          },
          "401": {
            "description": "No autorizado",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          },
          "403": {
            "description": "La factura pertenece a otro titular",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          },
          "404": {
            "description": "Factura no encontrada",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ErrorResponse" } } }
          }
        }
      }
    }
  },
  "components": {
    "securitySchemes": {
      "BearerAuth": { "type": "http", "scheme": "bearer", "bearerFormat": "JWT" }
    },
    "schemas": {
      "InvoiceStatus": {
        "type": "string",
        "enum": ["PAID", "PENDING", "OVERDUE", "CANCELLED"]
      },
      "InvoiceLineItem": {
        "type": "object",
        "required": ["description", "quantity", "unit_price", "subtotal"],
        "properties": {
          "description": { "type": "string" },
          "quantity": { "type": "integer", "minimum": 1 },
          "unit_price": { "type": "string" },
          "subtotal": { "type": "string" }
        }
      },
      "InvoiceSummary": {
        "type": "object",
        "required": ["id", "invoice_number", "owner_id", "issue_date", "due_date", "status", "currency", "total_amount"],
        "properties": {
          "id": { "type": "string" },
          "invoice_number": { "type": "string" },
          "owner_id": { "type": "string" },
          "issue_date": { "type": "string", "format": "date" },
          "due_date": { "type": "string", "format": "date" },
          "status": { "$ref": "#/components/schemas/InvoiceStatus" },
          "currency": { "type": "string", "minLength": 3, "maxLength": 3, "default": "USD" },
          "total_amount": { "type": "string" }
        }
      },
      "InvoiceDetail": {
        "allOf": [
          { "$ref": "#/components/schemas/InvoiceSummary" },
          {
            "type": "object",
            "required": ["tax_amount", "net_amount", "items"],
            "properties": {
              "tax_amount": { "type": "string" },
              "net_amount": { "type": "string" },
              "payment_method": { "type": "string", "nullable": true },
              "paid_at": { "type": "string", "format": "date", "nullable": true },
              "items": { "type": "array", "items": { "$ref": "#/components/schemas/InvoiceLineItem" } }
            }
          }
        ]
      },
      "PaginationMeta": {
        "type": "object",
        "required": ["page", "limit", "total_items", "total_pages"],
        "properties": {
          "page": { "type": "integer", "minimum": 1 },
          "limit": { "type": "integer", "minimum": 1, "maximum": 100 },
          "total_items": { "type": "integer", "minimum": 0 },
          "total_pages": { "type": "integer", "minimum": 0 }
        }
      },
      "PaginatedInvoiceResponse": {
        "type": "object",
        "required": ["items", "pagination"],
        "properties": {
          "items": { "type": "array", "items": { "$ref": "#/components/schemas/InvoiceSummary" } },
          "pagination": { "$ref": "#/components/schemas/PaginationMeta" }
        }
      },
      "ErrorResponse": {
        "type": "object",
        "required": ["detail", "code", "status_code"],
        "properties": {
          "detail": { "type": "string" },
          "code": { "type": "string" },
          "status_code": { "type": "integer" }
        }
      }
    }
  }
}
===END_CONTRACT===
</untrusted_reference_doc>

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Ejecuta las pruebas reales en la terminal/navegador del IDE** (ej: `pytest -v`) y captura la salida real (`stdout`, `stderr` y `exit_code`).
2. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados.
3. **Genera `.agentscontext/MEGA-028-API-002/4_QA_REPORT.json`** respetando EXACTAMENTE las 5 claves raíz obligatorias (`overall_status`, `test_execution`, `dod_audit`, `coderabbit_review`, `remediation_instructions`) con `total_tests` numérico y `dod_audit` como objeto con `po`, `uxui`, `arch`:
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
4. **Registra el resultado (Modo Híbrido / Laboratorio):**
   Puedes utilizar cualquiera de las vías habilitadas según tu entorno:

   - **Opción CLI Bridge (`BRIDGE_CLI` — Recomendada):**
  Ejecuta en tu terminal (usa `python3` en macOS/Linux si `python` no apunta a tu entorno):
  ```bash
  python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-API-002
  ```

   - **Opción Rama Git (`GIT_BRANCH`):**
  Asegura que `.agentscontext/MEGA-028-API-002/4_QA_REPORT.json` esté guardado y ejecuta:
  ```bash
  git add .
  git commit -m "test(MEGA-028-API-002): submit qa report"
  git push origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma)*

   - **Opción Registro en Estudio Web (`MANUAL_ZIP` / UI):**
  Copia o sube `.agentscontext/MEGA-028-API-002/4_QA_REPORT.json` en la pestaña de Auditoría QA de la aplicación web.

   *(Retrocompatibilidad terminal local: `python orchestrator.py --register-qa MEGA-028-API-002`)*