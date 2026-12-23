# MEGA-028-API-002 Plan de Implementación de Arquitectura

## 1. Diagrama de Secuencia (Mermaid.js)

```mermaid
sequenceDiagram
    participant Cliente as Cliente HTTP
    participant Router as Invoices Router (/api/invoices)
    participant Guard as Auth Guard (backend.auth)
    participant Service as InvoiceService
    participant Repo as InvoiceRepository
    participant PDF as ReceiptPDFGenerator

    %% Flujo 1: Listado paginado de facturas con filtros
    Note over Cliente,PDF: Flujo 1 - Listado paginado con filtros (GET /api/invoices)
    Cliente->>Router: GET /api/invoices?page=1&limit=10&status=PAID&start_date=2023-01-01&end_date=2023-12-31
    activate Router
    Router->>Guard: get_current_user(Authorization Bearer token)
    activate Guard
    Guard-->>Router: UserProfile o AuthHTTPException 401
    deactivate Guard
    deactivate Router

    alt Token JWT valido y parametros validos
        activate Router
        Router->>Service: list_invoices(owner_id, start_date, end_date, status, page, limit)
        activate Service
        Service->>Repo: find_by_owner(owner_id)
        activate Repo
        Repo-->>Service: list[InvoiceInDB]
        deactivate Repo
        Service->>Service: filter_and_paginate(items, filters, page, limit)
        Service-->>Router: PaginatedInvoiceResponse
        deactivate Service
        Router-->>Cliente: 200 OK PaginatedInvoiceResponse
        deactivate Router
    else Token ausente, expirado o invalido
        activate Router
        Router-->>Cliente: 401 Unauthorized ErrorResponse
        deactivate Router
    else Rango de fechas invalido (start_date mayor que end_date)
        activate Router
        Router-->>Cliente: 422 Unprocessable Entity ErrorResponse
        deactivate Router
    end

    %% Flujo 2: Consulta de detalle de factura por ID
    Note over Cliente,PDF: Flujo 2 - Detalle de factura (GET /api/invoices/{id})
    Cliente->>Router: GET /api/invoices/{id} [Authorization: Bearer access_token]
    activate Router
    Router->>Guard: get_current_user(credentials)
    activate Guard
    Guard-->>Router: UserProfile (id, email, role)
    deactivate Guard
    Router->>Service: get_invoice_for_owner(invoice_id, current_user.id)
    activate Service
    Service->>Repo: get_by_id(invoice_id)
    activate Repo
    Repo-->>Service: InvoiceInDB o None
    deactivate Repo
    Service-->>Router: Resultado de existencia y propiedad
    deactivate Service
    deactivate Router

    alt Factura existe y owner_id coincide con current_user.id
        activate Router
        Router-->>Cliente: 200 OK InvoiceDetail
        deactivate Router
    else Factura existe pero pertenece a otro titular
        activate Router
        Router-->>Cliente: 403 Forbidden ErrorResponse (FORBIDDEN_INVOICE_ACCESS)
        deactivate Router
    else Factura no existe
        activate Router
        Router-->>Cliente: 404 Not Found ErrorResponse (INVOICE_NOT_FOUND)
        deactivate Router
    end

    %% Flujo 3: Descarga de comprobante PDF
    Note over Cliente,PDF: Flujo 3 - Descarga de comprobante PDF (GET /api/invoices/{id}/receipt)
    Cliente->>Router: GET /api/invoices/{id}/receipt [Authorization: Bearer access_token]
    activate Router
    Router->>Guard: get_current_user(credentials)
    activate Guard
    Guard-->>Router: UserProfile (id, email, role)
    deactivate Guard
    Router->>Service: get_invoice_for_owner(invoice_id, current_user.id)
    activate Service
    Service->>Repo: get_by_id(invoice_id)
    activate Repo
    Repo-->>Service: InvoiceInDB o None
    deactivate Repo
    Service-->>Router: Resultado de existencia y propiedad
    deactivate Service
    deactivate Router

    alt Factura autorizada para el titular
        activate Router
        Router->>PDF: generate_receipt_pdf(invoice, current_user)
        activate PDF
        PDF-->>Router: bytes (documento PDF 1.4 valido)
        deactivate PDF
        Router-->>Cliente: 200 OK application/pdf Content-Disposition attachment filename=factura_{id}.pdf
        deactivate Router
    else Factura pertenece a otro titular
        activate Router
        Router-->>Cliente: 403 Forbidden ErrorResponse (FORBIDDEN_INVOICE_ACCESS)
        deactivate Router
    else Factura no existe
        activate Router
        Router-->>Cliente: 404 Not Found ErrorResponse (INVOICE_NOT_FOUND)
        deactivate Router
    end

```

## 2. Contratos de Datos y Esquema de Estado

### 2.1 Enumeraciones y Modelos Pydantic (`backend/invoices/schemas.py`)

Se reutiliza `ErrorResponse` y `UserProfile` desde `backend/auth/schemas.py` para mantener coherencia contractual estricta con `contracts/auth_openapi.json`. Los esquemas propios del dominio de facturación se definen con Pydantic v2:

```python
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class InvoiceStatus(str, Enum):
    PAID = "PAID"
    PENDING = "PENDING"
    OVERDUE = "OVERDUE"
    CANCELLED = "CANCELLED"


class InvoiceLineItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    description: str = Field(..., examples=["Suscripción Plan Empresarial - Marzo 2023"])
    quantity: int = Field(..., ge=1, examples=[1])
    unit_price: Decimal = Field(..., ge=0, decimal_places=2, examples=["150.00"])
    subtotal: Decimal = Field(..., ge=0, decimal_places=2, examples=["150.00"])


class InvoiceSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str = Field(..., examples=["1001"])
    invoice_number: str = Field(..., examples=["FAC-2023-0001"])
    owner_id: str = Field(..., examples=["usr-cliente-001"])
    issue_date: date = Field(..., examples=["2023-03-15"])
    due_date: date = Field(..., examples=["2023-04-14"])
    status: InvoiceStatus = Field(..., examples=[InvoiceStatus.PAID])
    currency: str = Field(default="USD", min_length=3, max_length=3, examples=["USD"])
    total_amount: Decimal = Field(..., ge=0, decimal_places=2, examples=["178.50"])


class InvoiceDetail(InvoiceSummary):
    tax_amount: Decimal = Field(..., ge=0, decimal_places=2, examples=["28.50"])
    net_amount: Decimal = Field(..., ge=0, decimal_places=2, examples=["150.00"])
    payment_method: Optional[str] = Field(default=None, examples=["Tarjeta de Crédito"])
    paid_at: Optional[date] = Field(default=None, examples=["2023-03-16"])
    items: List[InvoiceLineItem] = Field(default_factory=list)


class PaginationMeta(BaseModel):
    page: int = Field(..., ge=1, examples=[1])
    limit: int = Field(..., ge=1, le=100, examples=[10])
    total_items: int = Field(..., ge=0, examples=[3])
    total_pages: int = Field(..., ge=0, examples=[1])


class PaginatedInvoiceResponse(BaseModel):
    items: List[InvoiceSummary]
    pagination: PaginationMeta


class InvoiceInDB(InvoiceDetail):
    """Modelo interno almacenado en InvoiceRepository."""
    pass

```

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

### 2.3 Endpoints Expuestos

| Método | Ruta | Seguridad | Parámetros | Respuestas Documentadas |
| --- | --- | --- | --- | --- |
| `GET` | `/api/invoices` | `BearerAuth` | `page` (default `1`), `limit` (default `10`), `status` (opcional), `start_date` (opcional, `YYYY-MM-DD`), `end_date` (opcional, `YYYY-MM-DD`) | `200` (`PaginatedInvoiceResponse`), `401` (`ErrorResponse`), `422` (`ErrorResponse`) |
| `GET` | `/api/invoices/{id}` | `BearerAuth` + validación `owner_id` | Path `id: str` | `200` (`InvoiceDetail`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |
| `GET` | `/api/invoices/{id}/receipt` | `BearerAuth` + validación `owner_id` | Path `id: str` | `200` (`application/pdf` binario + header `Content-Disposition`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |

## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)

| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Consulta exitosa de facturas con filtros y paginación (Happy Path) | N/A (Backend API — Ruta `GET /api/invoices`, Handler `list_invoices_endpoint` y `InvoiceService.list_invoices`) | Envío de `GET /api/invoices?page=1&limit=10&status=PAID&start_date=2023-01-01&end_date=2023-12-31` con header `Authorization: Bearer {access_token}` de `cliente_test@example.com` | HTTP `200 OK` con `PaginatedInvoiceResponse` (`items` y `pagination`); todas las facturas retornadas tienen `owner_id == current_user.id`, `status == "PAID"` y `issue_date` dentro de `2023-01-01`..`2023-12-31` |
| Intento de consulta sin credenciales de autenticación (Edge Case) | N/A (Backend API — Ruta `GET /api/invoices`, Dependencia `get_current_user` de `backend/auth/router.py`) | Envío de `GET /api/invoices` sin header `Authorization` (o con Bearer token inválido/expirado) | HTTP `401 Unauthorized` con cuerpo `ErrorResponse` (`detail`, `code`, `status_code=401`) conforme a `contracts/auth_openapi.json` |
| Intento de descarga de comprobante inexistente (Edge Case) | N/A (Backend API — Ruta `GET /api/invoices/{id}/receipt`, Handler `download_invoice_receipt_endpoint` y `InvoiceService.get_invoice_for_owner`) | Envío de `GET /api/invoices/999999/receipt` con token JWT válido | HTTP `404 Not Found` con cuerpo `ErrorResponse` (`code="INVOICE_NOT_FOUND"`, `status_code=404`) indicando que la factura no fue encontrada |
| Aislamiento de facturas entre titulares (BR-02) | N/A (Backend API — Rutas `GET /api/invoices/{id}` y `GET /api/invoices/{id}/receipt`, Método `InvoiceService.get_invoice_for_owner`) | Usuario `cliente_test@example.com` autenticado solicita detalle o PDF de factura `"2001"` perteneciente a otro titular (`soporte_test@example.com`) | HTTP `403 Forbidden` con cuerpo `ErrorResponse` (`code="FORBIDDEN_INVOICE_ACCESS"`, `status_code=403`) |
| Verificación de cumplimiento de contrato OpenAPI y accesibilidad de endpoints | N/A (Backend API — Artefacto `contracts/invoices_openapi.json`, Función `export_invoices_openapi` y `ReceiptPDFGenerator.generate_receipt_pdf`) | Lectura/validación de `contracts/invoices_openapi.json` contra `app.openapi()` y solicitud `GET /api/invoices/{id}/receipt` para factura válida del titular | Archivo `contracts/invoices_openapi.json` existe en formato OpenAPI `3.x`, documenta `BearerAuth`, rutas `/api/invoices*`, errores `401`/`403`/`404`/`422` y respuesta `application/pdf`; la descarga real entrega bytes `%PDF-1.4...%%EOF` con `Content-Type: application/pdf` y `Content-Disposition: attachment; filename="factura_{id}.pdf"` |

## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-API/

* **`backend/invoices/__init__.py`** *(Crear)*: Expone `invoices_router`, `invoice_service`, `InvoiceHTTPException` y `generate_receipt_pdf`.
* **`backend/invoices/schemas.py`** *(Crear)*: Define `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse` e `InvoiceInDB`.
* **`backend/invoices/pdf_generator.py`** *(Crear)*: Implementa la generación determinista de comprobantes PDF 1.4 válidos en memoria (`generate_receipt_pdf(invoice: InvoiceDetail, owner_email: str) -> bytes`) con escapado seguro de cadenas PDF y tabla `xref` consistente.
* **`backend/invoices/service.py`** *(Crear)*: Define `InvoiceHTTPException`, `InvoiceRepository` (con dataset semilla vinculado a los `owner_id` reales de `backend/auth/service.py`) e `InvoiceService` (`list_invoices`, `get_invoice_for_owner`, `get_receipt_pdf`).
* **`backend/invoices/router.py`** *(Crear)*: Define `APIRouter(prefix="/api/invoices", tags=["Invoices"])` protegido por `Depends(get_current_user)` con los endpoints `GET /api/invoices`, `GET /api/invoices/{id}` y `GET /api/invoices/{id}/receipt`, anotando explícitamente modelos de respuesta, headers y códigos `200`, `401`, `403`, `404` y `422`.
* **`main.py`** *(Modificar)*: Registra `invoices_router` y el exception handler para `InvoiceHTTPException` devolviendo `ErrorResponse`; agrega la función `export_invoices_openapi(output_path: Path = Path("contracts/invoices_openapi.json"))` que exporta el subconjunto OpenAPI 3.x de facturación (incluyendo `components.securitySchemes.BearerAuth` y esquemas compartidos `ErrorResponse`) sin alterar `contracts/auth_openapi.json` ni los endpoints existentes de autenticación/smoke.
* **`app/main.py`** *(Revisar / Modificar si es el entrypoint activo)*: Verificar si `app/main.py` envuelve o instancia la aplicación FastAPI usada por `tests/conftest.py`; de ser así, asegurar que `invoices_router` y el handler de `InvoiceHTTPException` estén registrados en la instancia `app` principal sin duplicar rutas.
* **`contracts/invoices_openapi.json`** *(Crear)*: Especificación declarativa OpenAPI 3.x generada desde la aplicación FastAPI para las rutas `/api/invoices`, `/api/invoices/{id}` y `/api/invoices/{id}/receipt`.
* **`backend/tests/test_invoices.py`** *(Crear)*: Suite completa de pruebas Pytest con `TestClient` cubriendo BR-01 a BR-05, los 4 escenarios Gherkin, aislamiento `403` entre titulares, validación de rango de fechas `422`, validación de encabezados y contenido binario PDF, y verificación estricta del contrato `contracts/invoices_openapi.json`.

## 5. Plan de Construcción Paso a Paso para el Agente Desarrollador

1. **Inspeccionar el wiring existente de autenticación y punto de entrada:**
* Leer `main.py`, `app/main.py`, `backend/auth/router.py`, `backend/auth/service.py`, `backend/auth/schemas.py` y `contracts/auth_openapi.json` en `sandboxes/MEGA-028-API/`.
* Identificar: (a) cómo se importa `app` en `tests/conftest.py` y `backend/tests/test_auth.py`, (b) el nombre exacto de la dependencia `get_current_user` y el modelo `ErrorResponse` en `backend/auth/`, y (c) cómo están definidos los usuarios semilla (`cliente_test@example.com` y `soporte_test@example.com`) y sus `id` en `UserRepository`.


2. **Crear paquete `backend/invoices` y definir esquemas Pydantic:**
* Crear `backend/invoices/__init__.py`.
* Crear `backend/invoices/schemas.py` con `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse` e `InvoiceInDB` siguiendo exactamente la Sección 2.1.


3. **Implementar generador de PDF sin dependencias frágiles (`backend/invoices/pdf_generator.py`):**
* Implementar una función auxiliar `_escape_pdf_text(text: str) -> str` que normalice caracteres no ASCII básicos a Latin-1/ASCII seguro y escape `\`, `(` y `)`.
* Implementar `generate_receipt_pdf(invoice: InvoiceDetail, owner_email: str) -> bytes` construyendo un documento PDF 1.4 válido con:
* Encabezado `%PDF-1.4\n`.
* Objetos `1 0 obj` (Catalog), `2 0 obj` (Pages), `3 0 obj` (Page A4 `612 x 792`), `4 0 obj` (Font Type1 Helvetica) y `5 0 obj` (Stream con texto de comprobante: título, ID de factura, folio, correo del titular, fecha de emisión, vencimiento, estado, moneda, líneas de detalle, neto, impuesto y total).
* Cálculo exacto de offsets en bytes para la tabla `xref`, `trailer` con `/Size 6 /Root 1 0 R`, `startxref` y `%%EOF`.




4. **Implementar repositorio y lógica de negocio (`backend/invoices/service.py`):**
* Definir `InvoiceHTTPException(Exception)` con `status_code: int`, `detail: str` y `code: str` (compatible con `ErrorResponse`).
* Implementar `InvoiceRepository` poblando facturas semilla deterministas resolviendo dinámicamente los `owner_id` desde el repositorio de usuarios de `backend/auth/service.py`:
* Al menos 4 facturas para `cliente_test@example.com` con fechas en `2023` (ej. `"1001"` `PAID` `2023-03-15`, `"1002"` `PAID` `2023-07-20`, `"1003"` `PENDING` `2023-10-05`, `"1004"` `OVERDUE` `2024-01-10`) para cubrir filtros combinados de fecha, estado y paginación.
* Al menos 1 factura para `soporte_test@example.com` (ej. `"2001"` `PAID` `2023-05-12`) para probar el aislamiento por titular (`403 Forbidden`).


* Implementar `InvoiceService` con:
* `list_invoices(owner_id, start_date, end_date, status, page, limit) -> PaginatedInvoiceResponse`: validar que `start_date <= end_date` (de lo contrario lanzar `InvoiceHTTPException(422, "start_date no puede ser mayor que end_date", "INVALID_DATE_RANGE")`), filtrar estrictamente por `owner_id`, aplicar filtros de fecha y estado simultáneamente, ordenar por `(issue_date desc, id asc)` y calcular `total_items`, `total_pages` y slice paginado.
* `get_invoice_for_owner(invoice_id: str, owner_id: str) -> InvoiceDetail`: buscar por `invoice_id`; si no existe lanzar `404` (`INVOICE_NOT_FOUND`); si `invoice.owner_id != owner_id` lanzar `403` (`FORBIDDEN_INVOICE_ACCESS`); retornar `InvoiceDetail`.
* `get_receipt_pdf(invoice_id: str, owner: UserProfile) -> tuple[InvoiceDetail, bytes]`: invocar `get_invoice_for_owner` y luego `generate_receipt_pdf(invoice, owner.email)`.




5. **Implementar el router FastAPI (`backend/invoices/router.py`):**
* Crear `router = APIRouter(prefix="/api/invoices", tags=["Invoices"])`.
* Implementar `GET ""` (`list_invoices_endpoint`) con `Depends(get_current_user)`, query params `start_date`, `end_date`, `status`, `page=1`, `limit=10`, `response_model=PaginatedInvoiceResponse` y respuestas `401` y `422` tipadas con `ErrorResponse`.
* Implementar `GET "/{id}"` (`get_invoice_detail_endpoint`) con `Depends(get_current_user)`, `response_model=InvoiceDetail` y respuestas `401`, `403` y `404` tipadas con `ErrorResponse`.
* Implementar `GET "/{id}/receipt"` (`download_invoice_receipt_endpoint`) con `Depends(get_current_user)`, retornando `Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="factura_{invoice.id}.pdf"'})` y declarando en `responses` el esquema `200` con `content: {"application/pdf": {"schema": {"type": "string", "format": "binary"}}}` y `headers: {"Content-Disposition": {"description": "Adjunto PDF descargable", "schema": {"type": "string"}}}`, además de `401`, `403` y `404` con `ErrorResponse`.


6. **Registrar el módulo en la app FastAPI y exportar `contracts/invoices_openapi.json`:**
* Registrar `invoices_router` y el handler global de `InvoiceHTTPException` (devolviendo `JSONResponse(status_code=exc.status_code, content=ErrorResponse(...).model_dump())`) en `main.py` (y reflejar en `app/main.py` si corresponde al entrypoint principal).
* Implementar `export_invoices_openapi(output_path: Path = Path("contracts/invoices_openapi.json"))` generando el documento OpenAPI 3.x a partir de `app.openapi()` (asegurando que incluya las rutas `/api/invoices`, `/api/invoices/{id}`, `/api/invoices/{id}/receipt`, `components.securitySchemes.BearerAuth` y todos los esquemas referenciados).
* Ejecutar la exportación para crear `contracts/invoices_openapi.json` y verificar que `contracts/auth_openapi.json` permanezca intacto.


7. **Implementar suite de pruebas (`backend/tests/test_invoices.py`) y validar todo el workspace:**
* Escribir tests Pytest con `TestClient` cubriendo:
* **Happy Path listado filtrado y paginado:** login real vía `POST /api/auth/login` con `cliente_test@example.com`, consulta `GET /api/invoices?page=1&limit=10&status=PAID&start_date=2023-01-01&end_date=2023-12-31`, verificación de `200`, metadatos `pagination`, pertenencia exclusiva al titular y cumplimiento de filtros; prueba adicional de `limit=1&page=2`.
* **Detalle de factura:** `GET /api/invoices/1001` retorna `200` con `items`, `net_amount`, `tax_amount` y `total_amount`.
* **Descarga PDF válida:** `GET /api/invoices/1001/receipt` retorna `200`, `Content-Type == "application/pdf"`, `Content-Disposition == 'attachment; filename="factura_1001.pdf"'`, bytes que inician con `b"%PDF-1.4"` y terminan con `b"%%EOF"`.
* **Seguridad `401 Unauthorized`:** peticiones sin token y con token inválido a `GET /api/invoices`, `GET /api/invoices/1001` y `GET /api/invoices/1001/receipt` retornan `401` con `ErrorResponse`.
* **Aislamiento `403 Forbidden`:** `cliente_test@example.com` intentando consultar `GET /api/invoices/2001` y `GET /api/invoices/2001/receipt` recibe `403` con `ErrorResponse`, y `"2001"` nunca aparece en su listado `GET /api/invoices`.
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