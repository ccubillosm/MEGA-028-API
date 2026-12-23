# Orden de Trabajo para Agente Desarrollador (Google Antigravity)

**Iniciativa:** [MEGA-028-API-002] Backend de Consulta de Facturas y Descarga de Comprobantes
**Proyecto:** `MEGA-028-API` | **Perfil Técnico:** `org1_backend_api_python_fastapi` (Backend API (Python FastAPI + Pytest))
**Espacio de Trabajo (Repositorio):** `./`
**Estado:** 06_DEV_WORKING
**Reglas Obligatorias:** Lee y respeta `.antigravity/rules.md` (Específicas de org1_backend_api_python_fastapi)
**Contexto del Proyecto:** `./PROJECT_CONTEXT.md` (`sandboxes/MEGA-028-API/PROJECT_CONTEXT.md`)

---

## 📦 CONTRATOS UPSTREAM INMUTABLES (SELLADOS VÍA CONSTELLATION BUS)
> Los siguientes contratos canónicos han sido sellados criptográficamente y montados en tu espacio de trabajo:

- **`services/MEGA-028-API-002/contracts/auth_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-001`):
  - **SHA-256 Canónico Esperado:** `e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85`
  - **Estado Inyección:** `VALID`
  - **Regla Estricta (BR-01 / CU-EDGE-02):** Este archivo es de SOLO LECTURA. Cualquier alteración local romperá el hash SHA-256 e impedirá avanzar a Certificación QA. Tus componentes y aserciones deben consumir e integrarse estrictamente contra los endpoints, métodos, payloads y nombres de campos declarados exactamente en esta especificación.
  - **Especificación Exacta del Contrato (ÚNICA FUENTE DE VERDAD):**
```json
{
  "openapi": "3.0.3",
  "info": {
    "title": "MEGA-028 API - Servicio de Autenticación JWT",
    "description": "Contrato base OpenAPI 3.0.3 para autenticación mediante Bearer JWT, renovación de sesión y control de acceso basado en roles (cliente, soporte).",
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
      "name": "Auth",
      "description": "Operaciones de inicio de sesión, renovación de tokens, perfil de usuario y verificación de rol."
    }
  ],
  "paths": {
    "/api/auth/login": {
      "post": {
        "tags": ["Auth"],
        "summary": "Iniciar sesión y emitir tokens JWT",
        "description": "Valida las credenciales del usuario contra el almacén con hashes bcrypt y retorna un access_token de vida corta y un refresh_token.",
        "operationId": "login",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/LoginRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Autenticación exitosa",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TokenResponse"
                }
              }
            }
          },
          "401": {
            "description": "Credenciales inválidas",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ErrorResponse"
                },
                "example": {
                  "detail": "Credenciales inválidas",
                  "code": "INVALID_CREDENTIALS"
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
      }
    },
    "/api/auth/refresh": {
      "post": {
        "tags": ["Auth"],
        "summary": "Renovar tokens de sesión JWT",
        "description": "Valida un refresh_token vigente y emite un nuevo par de access_token y refresh_token.",
        "operationId": "refreshToken",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/RefreshTokenRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Tokens renovados exitosamente",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TokenResponse"
                }
              }
            }
          },
          "401": {
            "description": "Refresh token inválido, expirado o de tipo incorrecto",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ErrorResponse"
                },
                "example": {
                  "detail": "Refresh token inválido o expirado",
                  "code": "INVALID_REFRESH_TOKEN"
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
      }
    },
    "/api/auth/me": {
      "get": {
        "tags": ["Auth"],
        "summary": "Obtener perfil del usuario autenticado",
        "description": "Retorna el perfil público del usuario (sin contraseña ni hash) correspondiente al access_token Bearer enviado en la cabecera Authorization.",
        "operationId": "getCurrentUserProfile",
        "security": [
          {
            "BearerAuth": []
          }
        ],
        "responses": {
          "200": {
            "description": "Perfil del usuario autenticado",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/UserResponse"
                }
              }
            }
          },
          "401": {
            "description": "Token ausente, inválido o expirado",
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
          }
        }
      }
    },
    "/api/auth/soporte/check": {
      "get": {
        "tags": ["Auth"],
        "summary": "Verificar acceso exclusivo para rol soporte",
        "description": "Ruta protegida de verificación RBAC que solo permite el acceso a usuarios autenticados con rol soporte.",
        "operationId": "checkSoporteRoleAccess",
        "security": [
          {
            "BearerAuth": []
          }
        ],
        "responses": {
          "200": {
            "description": "Acceso autorizado para rol soporte",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/RoleCheckResponse"
                }
              }
            }
          },
          "401": {
            "description": "Token ausente, inválido o expirado",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ErrorResponse"
                },
                "example": {
                  "detail": "Token inválido o expirado",
                  "code": "UNAUTHORIZED"
                }
              }
            }
          },
          "403": {
            "description": "El usuario autenticado no posee el rol requerido",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ErrorResponse"
                },
                "example": {
                  "detail": "No cuenta con los permisos necesarios para realizar la acción",
                  "code": "FORBIDDEN"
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
        "description": "Rol autorizado del usuario dentro del sistema."
      },
      "LoginRequest": {
        "type": "object",
        "title": "LoginRequest",
        "required": ["email", "password"],
        "properties": {
          "email": {
            "type": "string",
            "format": "email",
            "example": "cliente_test@example.com"
          },
          "password": {
            "type": "string",
            "format": "password",
            "minLength": 1,
            "example": "Password123!"
          }
        }
      },
      "RefreshTokenRequest": {
        "type": "object",
        "title": "RefreshTokenRequest",
        "required": ["refresh_token"],
        "properties": {
          "refresh_token": {
            "type": "string",
            "minLength": 1,
            "example": "eyJhb
... [contenido truncado]
```

---
## 🎯 Instrucciones de Ejecución Backend (API REST / FastAPI)
1. Lee detalladamente el plan de arquitectura: `.agentscontext/MEGA-028-API-002/2B_IMPLEMENTATION_PLAN.md`.
2. Nota: Especificación UX/UI omitida en este perfil.
3. Consulta el contexto del proyecto en: `./PROJECT_CONTEXT.md`.
4. **ARQUITECTURA MODULAR MULTI-NODO Y SEGURIDAD COMPARTIDA (PROYECTO COMPARTIDO):**
   - Implementa tus modelos Pydantic en `app/schemas/mega_028_api_002.py`.
   - Implementa tus endpoints en `app/routers/mega_028_api_002.py` exponiendo obligatoriamente `router = APIRouter()`.
   - Implementa lógica de negocio en `app/services/mega_028_api_002.py` y pruebas en `tests/test_mega_028_api_002.py`.
   - **CONVENCIÓN JWT OBLIGATORIA:** Usa `os.getenv('JWT_SECRET_KEY', 'constellation-shared-jwt-secret-2026')` con algoritmo `HS256` y claim estándar `sub` para el identificador del cliente/comercio en todos los servicios.
   - **PROHIBIDO sobrescribir `app/main.py` o `main.py`** (el ensamblador dinámico monta automáticamente todos los módulos de `app/routers/`).
5. **IMPORTANTE:** Respeta estrictamente los endpoints, métodos HTTP, validaciones de tipos y códigos de respuesta (200, 201, 400, 404, 422) definidos en la matriz de trazabilidad para que la certificación de QA sea exitosa.
6. **SMOKE TEST:** Si el sandbox contiene `tests/test_smoke.py`, asegúrate de mantenerlo alineado con los endpoints reales implementados en la API (o validando `GET /openapi.json` además de los endpoints del contrato) para evitar falsos positivos en `pytest`.



---

### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# MEGA-028-API-002 Plan de Implementación de Arquitectura\n## 1. Diagrama de Secuencia (Mermaid.js)\nsequenceDiagram\nparticipant Cliente as Cliente HTTP\nparticipant Router as Invoices Router (/api/invoices)", "sections": [{"seccion": "1. Diagrama de Secuencia (Mermaid.js)", "chunk_count": 20, "section_key": "GENERAL", "chunk_indices": [0, 2, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 0, 1], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "DATA_MODELS", "chunk_indices": [1], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "API_CONTRACTS", "chunk_indices": [3], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [4], "es_contrato_exacto": true}, {"seccion": "3. Reglas de Negocio (Business Rules)", "chunk_count": 2, "section_key": "BUSINESS_RULES", "chunk_indices": [3, 4], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [5], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "ARCH_PLAN": {"v": 3, "author": "HUMANO_MANUAL"}}, "issue_key": "MEGA-028-API-002", "updated_at": "2026-12-23T00:21:09.366293+00:00", "initiative_id": 100, "schema_version": "2.0.0", "completed_stages": ["ARCH", "PO"], "etapa_completada": "ARCH"}
```

### SECCIONES CONTRACTUALES EXACTAS
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** cliente titular autenticado en la plataforma
**Quiero** consultar mi historial de facturas mediante filtros avanzados y descargar los comprobantes en formato PDF
**Para** llevar un control contable preciso y respaldar mis transacciones de manera oportuna y legal  
---

#### [PO:ACCEPTANCE_CRITERIA]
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

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Todo endpoint bajo el prefijo `/api/invoices` requiere obligatoriamente un token JWT válido y activo en el header `Authorization: Bearer <token>`, validado según las especificaciones de `auth_openapi.json`.
- **BR-02:** Los usuarios autenticados únicamente pueden consultar y descargar facturas que pertenezcan estrictamente a su propio ID de titular (`owner_id`). Intentar acceder a facturas de terceros debe retornar un error `403 Forbidden`.

- **BR-03:** El endpoint de listado (`GET /api/invoices`) debe aplicar de manera simultánea los filtros opcionales de rango de fechas (`start_date`, `end_date`), estado de la factura (`status`) y soportar paginación obligatoria mediante los parámetros `page` y `limit` (con valores por defecto definidos en el contrato).
- **BR-04:** El servicio de descarga de comprobantes (`GET /api/invoices/{id}/receipt`) debe generar y retornar un archivo binario con cabeceras HTTP correctas (`Content-Type: application/pdf` y `Content-Disposition: attachment; filename="factura_{id}.pdf"`).
- **BR-05:** Si se solicita una factura cuyo identificador `{id}` no existe en el sistema, el backend debe retornar un código de error `404 Not Found`.  
---

#### [ARCH:API_CONTRACTS]
### 2.3 Endpoints Expuestos  
| Método | Ruta | Seguridad | Parámetros | Respuestas Documentadas |
| --- | --- | --- | --- | --- |
| `GET` | `/api/invoices` | `BearerAuth` | `page` (default `1`), `limit` (default `10`), `status` (opcional), `start_date` (opcional, `YYYY-MM-DD`), `end_date` (opcional, `YYYY-MM-DD`) | `200` (`PaginatedInvoiceResponse`), `401` (`ErrorResponse`), `422` (`ErrorResponse`) |
| `GET` | `/api/invoices/{id}` | `BearerAuth` + validación `owner_id` | Path `id: str` | `200` (`InvoiceDetail`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |
| `GET` | `/api/invoices/{id}/receipt` | `BearerAuth` + validación `owner_id` | Path `id: str` | `200` (`application/pdf` binario + header `Content-Disposition`), `401` (`ErrorResponse`), `403` (`ErrorResponse`), `404` (`ErrorResponse`) |

#### [ARCH:DATA_MODELS]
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

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* Crear `backend/invoices/__init__.py`.
* Crear `backend/invoices/schemas.py` con `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse` e `InvoiceInDB` siguiendo exactamente la Sección 2.1.  
3. **Implementar generador de PDF sin dependencias frágiles (`backend/invoices/pdf_generator.py`):**
* Implementar una función auxiliar `_escape_pdf_text(text: str) -> str` que normalice caracteres no ASCII básicos a Latin-1/ASCII seguro y escape `\`, `(` y `)`.
* Implementar `generate_receipt_pdf(invoice: InvoiceDetail, owner_email: str) -> bytes` construyendo un documento PDF 1.4 válido con:
* Encabezado `%PDF-1.4\n`.
</untrusted_reference_doc>

---

> **Advertencia Greenfield Incremental (`OVER_BUDGET`):** El código base actual (19 archivos, 43.5 KB) supera el límite de 40 KB para inyección automática en modo `GREENFIELD`. No se volcará el código completo en el prompt; se recomienda migrar el proyecto a modo **`BROWNFIELD`** con Git para trabajar con Cartographer y parches quirúrgicos.

## FASE FINAL DE DESARROLLO: HANDOFF OBLIGATORIO A QA (PROHIBIDO CERRAR INICIATIVA)

**IMPORTANTE:** NO ejecutes ningún script que marque la iniciativa como `COMPLETED` ni corras el antiguo `qa_agent.py` automático. Tu trabajo en esta etapa de Desarrollo termina dejando preparado el entorno y el prompt dinámico para la etapa de **QA en Antigravity**.

Cuando hayas terminado de implementar y compilar el código en `./`, ejecuta obligatoriamente estos 2 pasos finales:

### PASO 1: Generar el archivo `.agentscontext/MEGA-028-API-002/4_QA_TASK.md`
Basándote en el código real que acabas de escribir (nombres exactos de archivos, rutas, endpoints, selectores DOM/HTML o direcciones de memoria/subrutinas ASM) y cruzándolo con los contratos disponibles:
- `.agentscontext/MEGA-028-API-002/1_PO_SPEC.md`
- `.agentscontext/MEGA-028-API-002/2B_IMPLEMENTATION_PLAN.md`
- `./PROJECT_CONTEXT.md`

Crea el archivo `.agentscontext/MEGA-028-API-002/4_QA_TASK.md` con la siguiente estructura exacta (rellenando las secciones entre corchetes con los datos reales de tu implementación):

```markdown
# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-API-002
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `.agentscontext/MEGA-028-API-002`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, diseñar y escribir las pruebas automatizadas en la tecnología correspondiente al proyecto, ejecutarlas en la terminal y registrar el veredicto certificando el Definition of Done (DoD).

## 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
[LISTAR AQUÍ LOS ARCHIVOS CREADOS/MODIFICADOS EN `./`, SUS FUNCIONES, ENDPOINTS, SELECTORES UI O SUBRUTINAS PRINCIPALES Y CÓMO SE COMPILA/EJECUTA LA APLICACIÓN]

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` y los contratos en `.agentscontext/MEGA-028-API-002/`. Debes escribir y ejecutar en `./` una suite de pruebas automatizadas en la tecnología nativa del proyecto que valide:

1. **Pruebas Funcionales de Casos de Uso:**
   [DETALLAR AQUÍ CADA CRITERIO DE ACEPTACIÓN Y QUÉ FUNCIÓN/RUTA/INTERACCIÓN REAL DEL CÓDIGO DEBE PROBAR EL TEST]

2. **Pruebas de Paridad Visual y Diseño:**
   [DETALLAR AQUÍ QUÉ COMPONENTES O LAYOUT DEBEN VERIFICARSE, O INDICAR 'N/A' SI UX/UI FUE OMITIDO]

3. **Pruebas de Arquitectura y Anti-Stubs:**
   [DETALLAR AQUÍ CONTRATOS, MANEJO DE ERRORES Y AUSENCIA DE STUBS, O INDICAR 'N/A' SI ARCH FUE OMITIDO]

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
   - Validar conformidad estricta contra `services/MEGA-028-API-002/contracts/auth_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Escribe el archivo de pruebas** dentro de `./tests/` (o la ruta de tests del proyecto).
2. **Ejecuta las pruebas en la terminal del IDE** y captura la salida real (`stdout`, `stderr` y `exit_code`).
3. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados en `./`.
4. **Genera el archivo `.agentscontext/MEGA-028-API-002/4_QA_REPORT.json`** respetando estrictamente el esquema JSON oficial y un resumen legible en `.agentscontext/MEGA-028-API-002/QA_REPORT.txt`.
   - **Regla de Oro:** Si al menos 1 test falla o si cualquier DoD activo incumple un requisito, `overall_status` DEBE ser `"REJECTED"`.
5. **Cierre y envío del reporte QA:** Si creaste o ajustaste pruebas productivas, haz `git add <tests> && git commit -m "test(MEGA-028-API-002): suite de verificación QA" && git push origin main` (nunca agregues `.agentscontext/` ni `.DS_Store`). Tras generar `.agentscontext/MEGA-028-API-002/4_QA_REPORT.json`, ejecuta:
   ```bash
   python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-API-002
   ```
   (o registra el resultado en la pestaña QA de la plataforma web). Al aprobarse (`PASSED`), la iniciativa se promoverá a `08_PR_REVIEW` con Pull Request si el proyecto tiene repositorio Git.
```

### PASO 2: Notificar Entrega de Desarrollo (Modo Híbrido / Laboratorio)
Puedes utilizar cualquiera de las siguientes vías habilitadas:

- **Opción CLI Bridge (`BRIDGE_CLI`):**
  Asegura `.agentscontext/MEGA-028-API-002/3_DEV_OUTPUT.md` con el resumen técnico real de archivos y pruebas, y ejecuta en tu terminal:
  ```bash
  python3 .agentscontext/ma_bridge.py complete-dev --issue MEGA-028-API-002 --push
  ```

- **Opción Rama Git (`GIT_BRANCH`):**
  Asegura `.agentscontext/MEGA-028-API-002/3_DEV_OUTPUT.md` (excluye `.agentscontext/`, `.antigravity/`, `PROJECT_CONTEXT.md` y `.DS_Store` del commit; **PROHIBIDO** hacer `git push` directo a `main`) y ejecuta:
  ```bash
  git checkout -b main 2>/dev/null || git checkout main
  git add <archivos_de_codigo>
  git commit -m "feat(MEGA-028-API-002): complete dev task"
  git push -u origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma web para certificar)*

- **Opción Manual (`MANUAL_ZIP`):**
  Copia o sube el contenido de `.agentscontext/MEGA-028-API-002/3_DEV_OUTPUT.md` en la pestaña de Desarrollo de la plataforma web.

*(Retrocompatibilidad terminal local: `python orchestrator.py --handoff-qa MEGA-028-API-002`)*