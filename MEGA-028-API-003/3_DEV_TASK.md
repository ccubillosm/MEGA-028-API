# Orden de Trabajo para Agente Desarrollador (Google Antigravity)

**Iniciativa:** [MEGA-028-API-003] Backend de Panel de Soporte y Gestión de Tickets
**Proyecto:** `MEGA-028-API` | **Perfil Técnico:** `org1_backend_api_python_fastapi` (Backend API (Python FastAPI + Pytest))
**Espacio de Trabajo (Repositorio):** `./`
**Estado:** 06_DEV_WORKING
**Reglas Obligatorias:** Lee y respeta `.antigravity/rules.md` (Específicas de org1_backend_api_python_fastapi)
**Contexto del Proyecto:** `./PROJECT_CONTEXT.md`

---

## 🔄 PASO 0: SINCRONIZACIÓN GIT Y CONTEXTO (OBLIGATORIO ANTES DE EDITAR)
Antes de leer o editar código, sincroniza `main` y posiciona `feat/MEGA-028-API-003` desde `origin/main` ejecutando:
```bash
python3 .agentscontext/ma_bridge.py pull-context --issue MEGA-028-API-003
```
*(Este comando descarga `.agentscontext/MEGA-028-API-003/`, ejecuta `git fetch origin main` y crea/posiciona `feat/MEGA-028-API-003` sobre el último `origin/main` si no hay cambios productivos sin commit. Si el script no existe aún, ejecuta `git fetch origin main && git checkout -B feat/MEGA-028-API-003 origin/main`.)*

## 📦 CONTRATOS UPSTREAM INMUTABLES (SELLADOS VÍA CONSTELLATION BUS)
> Los siguientes contratos canónicos han sido sellados criptográficamente y montados en tu espacio de trabajo:

- **`services/MEGA-028-API-003/contracts/auth_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-001`):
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
1. Lee detalladamente el plan de arquitectura: `.agentscontext/MEGA-028-API-003/2B_IMPLEMENTATION_PLAN.md`.
2. Nota: Especificación UX/UI omitida en este perfil.
3. Consulta el contexto del proyecto en: `./PROJECT_CONTEXT.md`.
4. **ARQUITECTURA MODULAR MULTI-NODO Y SEGURIDAD COMPARTIDA (PROYECTO COMPARTIDO):**
   - Implementa tus modelos Pydantic en `app/schemas/mega_028_api_003.py`.
   - Implementa tus endpoints en `app/routers/mega_028_api_003.py` exponiendo obligatoriamente `router = APIRouter()`.
   - Implementa lógica de negocio en `app/services/mega_028_api_003.py` y pruebas en `tests/test_mega_028_api_003.py`.
   - **CONVENCIÓN JWT OBLIGATORIA:** Usa `os.getenv('JWT_SECRET_KEY', 'constellation-shared-jwt-secret-2026')` con algoritmo `HS256` y claim estándar `sub` para el identificador del cliente/comercio en todos los servicios.
   - **PROHIBIDO sobrescribir `app/main.py` o `main.py`** (el ensamblador dinámico monta automáticamente todos los módulos de `app/routers/`).
5. **IMPORTANTE:** Respeta estrictamente los endpoints, métodos HTTP, validaciones de tipos y códigos de respuesta (200, 201, 400, 404, 422) definidos en la matriz de trazabilidad para que la certificación de QA sea exitosa.
6. **SMOKE TEST:** Si el sandbox contiene `tests/test_smoke.py`, asegúrate de mantenerlo alineado con los endpoints reales implementados en la API (o validando `GET /openapi.json` además de los endpoints del contrato) para evitar falsos positivos en `pytest`.



---

### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# MEGA-028-API-003 Plan de Implementación de Arquitectura\n## 1. Diagrama de Secuencia (Mermaid.js)\nsequenceDiagram\nparticipant Cliente as Cliente HTTP (Cliente o Soporte)\nparticipant Router as Support Router (/api/support)", "sections": [{"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 4, "section_key": "API_CONTRACTS", "chunk_indices": [1, 2, 5, 19], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "DATA_MODELS", "chunk_indices": [3], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 3, "section_key": "BUSINESS_RULES", "chunk_indices": [4, 2, 3], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [6], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [4], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "ARCH_PLAN": {"v": 1, "author": "HUMANO_MANUAL"}}, "issue_key": "MEGA-028-API-003", "updated_at": "2026-12-23T00:46:52.266783+00:00", "initiative_id": 101, "schema_version": "2.0.0", "completed_stages": ["ARCH", "PO"], "etapa_completada": "ARCH"}
```

### SECCIONES CONTRACTUALES EXACTAS
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** usuario del sistema (Cliente o Agente de Soporte)
**Quiero** gestionar y consultar tickets de soporte a través de una API segura
**Para** resolver incidencias de manera eficiente, manteniendo un control estricto sobre el ciclo de vida y los permisos de acceso

#### [PO:ACCEPTANCE_CRITERIA]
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

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Todo endpoint de la API de soporte debe estar protegido mediante autenticación JWT basada en el esquema definido en `auth_openapi.json`.
- **BR-02:** Los usuarios con rol `Cliente` solo pueden crear tickets y consultar/actualizar exclusivamente sus propios tickets. Los usuarios con rol `Agente` pueden consultar todos los tickets y actualizar cualquier ticket del sistema.
- **BR-03:** El ciclo de vida válido de un ticket contempla los estados: `abierto`, `en_progreso`, `resuelto` y `cerrado`. Un ticket en estado `cerrado` no puede recibir nuevas actualizaciones ni respuestas.

- **BR-04:** La creación de un ticket (`POST /api/support/tickets`) requiere obligatoriamente un `asunto` y una `descripcion`. El estado inicial por defecto será `abierto`.
- **BR-05:** El contrato OpenAPI resultante de la API de soporte debe exportarse formalmente en `contracts/support_openapi.json` y mantenerse sincronizado con la implementación en `backend/support/router.py`.

#### [ARCH:API_CONTRACTS]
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

#### [ARCH:DATA_MODELS]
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

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Creación exitosa de un ticket por parte de un cliente (Happy Path) | N/A (Backend API — Ruta `POST /api/support/tickets`, Handler `create_ticket_endpoint` y `SupportService.create_ticket`) | Cliente autenticado con Bearer JWT envía `POST /api/support/tickets` con `asunto: "Error de login"` y `descripcion: "No puedo acceder a mi cuenta"` | HTTP `201 Created` con `TicketDetail` conteniendo `id` generado, `estado="abierto"`, `owner_email` del cliente y persistencia verificable en `TicketRepository` |
| Intento de actualizar un ticket cerrado (Edge Case) | N/A (Backend API — Ruta `PATCH /api/support/tickets/{id}`, Handler `update_ticket_endpoint` y `SupportService.update_ticket`) | Usuario con rol `soporte` (Agente) envía `PATCH /api/support/tickets/TICK-999` (estado `cerrado`) con nueva `respuesta` | HTTP `400 Bad Request` con `ErrorResponse` (`code="TICKET_CLOSED"`, `detail="No se pueden modificar tickets cerrados"`) sin alterar el ticket |
| Acceso no autorizado a tickets de otro cliente (Edge Case / Validación de Permisos) | N/A (Backend API — Ruta `GET /api/support/tickets/{id}`, Handler `get_ticket_endpoint` y `SupportService.get_ticket_by_id`) | Cliente 2 autenticado solicita `GET /api/support/tickets/TICK-001` perteneciente a Cliente 1 | HTTP `403 Forbidden` con `ErrorResponse` (`code="FORBIDDEN"`, `detail="No cuenta con los permisos necesarios para acceder a este ticket"`) |
| Requisito No Funcional de Seguridad y Contrato OpenAPI | N/A (Backend API — Ruta `GET /api/support/tickets`, Dependencia `get_current_user` y función `export_support_openapi`) | Usuario anónimo invoca `GET /api/support/tickets` sin cabecera `Authorization` y suite valida `contracts/support_openapi.json` | HTTP `401 Unauthorized` con `ErrorResponse` (`code="UNAUTHORIZED"`) y contrato `contracts/support_openapi.json` válido en OpenAPI `3.0.3` alineado a `auth_openapi.json` |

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

---

> **Advertencia Greenfield Incremental (`OVER_BUDGET`):** El código base actual (32 archivos, 99.3 KB) supera el límite de 40 KB para inyección automática en modo `GREENFIELD`. No se volcará el código completo en el prompt; se recomienda migrar el proyecto a modo **`BROWNFIELD`** con Git para trabajar con Cartographer y parches quirúrgicos.

## FASE FINAL DE DESARROLLO: HANDOFF OBLIGATORIO A QA (PROHIBIDO CERRAR INICIATIVA)

**IMPORTANTE:** NO ejecutes ningún script que marque la iniciativa como `COMPLETED` ni corras el antiguo `qa_agent.py` automático. Tu trabajo en esta etapa de Desarrollo termina dejando preparado el entorno y el prompt dinámico para la etapa de **QA en Antigravity**.

Cuando hayas terminado de implementar y compilar el código en `./`, ejecuta obligatoriamente estos 2 pasos finales:

### PASO 1: Generar el archivo `.agentscontext/MEGA-028-API-003/4_QA_TASK.md`
Basándote en el código real que acabas de escribir (nombres exactos de archivos, rutas, endpoints, selectores DOM/HTML o direcciones de memoria/subrutinas ASM) y cruzándolo con los contratos disponibles:
- `.agentscontext/MEGA-028-API-003/1_PO_SPEC.md`
- `.agentscontext/MEGA-028-API-003/2B_IMPLEMENTATION_PLAN.md`
- `./PROJECT_CONTEXT.md`

Crea el archivo `.agentscontext/MEGA-028-API-003/4_QA_TASK.md` con la siguiente estructura exacta (rellenando las secciones entre corchetes con los datos reales de tu implementación):

```markdown
# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-API-003
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `.agentscontext/MEGA-028-API-003`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, diseñar y escribir las pruebas automatizadas en la tecnología correspondiente al proyecto, ejecutarlas en la terminal y registrar el veredicto certificando el Definition of Done (DoD).

## 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
[LISTAR AQUÍ LOS ARCHIVOS CREADOS/MODIFICADOS EN `./`, SUS FUNCIONES, ENDPOINTS, SELECTORES UI O SUBRUTINAS PRINCIPALES Y CÓMO SE COMPILA/EJECUTA LA APLICACIÓN]

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` y los contratos en `.agentscontext/MEGA-028-API-003/`. Debes escribir y ejecutar en `./` una suite de pruebas automatizadas en la tecnología nativa del proyecto que valide:

1. **Pruebas Funcionales de Casos de Uso:**
   [DETALLAR AQUÍ CADA CRITERIO DE ACEPTACIÓN Y QUÉ FUNCIÓN/RUTA/INTERACCIÓN REAL DEL CÓDIGO DEBE PROBAR EL TEST]

2. **Pruebas de Paridad Visual y Diseño:**
   [DETALLAR AQUÍ QUÉ COMPONENTES O LAYOUT DEBEN VERIFICARSE, O INDICAR 'N/A' SI UX/UI FUE OMITIDO]

3. **Pruebas de Arquitectura y Anti-Stubs:**
   [DETALLAR AQUÍ CONTRATOS, MANEJO DE ERRORES Y AUSENCIA DE STUBS, O INDICAR 'N/A' SI ARCH FUE OMITIDO]

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
   - Validar conformidad estricta contra `services/MEGA-028-API-003/contracts/auth_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Escribe el archivo de pruebas** dentro de `./tests/` (o la ruta de tests del proyecto).
2. **Ejecuta las pruebas en la terminal del IDE** y captura la salida real (`stdout`, `stderr` y `exit_code`).
3. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados en `./`.
4. **Genera el archivo `.agentscontext/MEGA-028-API-003/4_QA_REPORT.json`** respetando estrictamente el esquema JSON oficial y un resumen legible en `.agentscontext/MEGA-028-API-003/QA_REPORT.txt`.
   - **Regla de Oro:** Si al menos 1 test falla o si cualquier DoD activo incumple un requisito, `overall_status` DEBE ser `"REJECTED"`.
5. **Cierre y envío del reporte QA:** Si creaste o ajustaste pruebas productivas, haz `git add <tests> && git commit -m "test(MEGA-028-API-003): suite de verificación QA" && git push origin feat/MEGA-028-API-003` (nunca agregues `.agentscontext/` ni `.DS_Store`). Tras generar `.agentscontext/MEGA-028-API-003/4_QA_REPORT.json`, ejecuta:
   ```bash
   python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-API-003
   ```
   (o registra el resultado en la pestaña QA de la plataforma web). Al aprobarse (`PASSED`), la iniciativa se promoverá a `08_PR_REVIEW` con Pull Request si el proyecto tiene repositorio Git.
```

### PASO 2: Generar `3_DEV_OUTPUT.md`, Publicar Código Limpio y Notificar Entrega (`ma_bridge.py`)
1. **Crea `.agentscontext/MEGA-028-API-003/3_DEV_OUTPUT.md` local** con el resumen real de archivos creados/modificados y resultados de compilación/pruebas (excluye `.agentscontext/`, `.antigravity/`, `PROJECT_CONTEXT.md` y `.DS_Store` del commit Git; `3_DEV_OUTPUT.md` se transmite vía `ma_bridge.py`).
2. **Publica únicamente tu código productivo en la rama dedicada `feat/MEGA-028-API-003` (PROHIBIDO pushear a `main`):**
   ```bash
   git fetch origin main
   # Crea o posiciona la rama de trabajo (PROHIBIDO commit/push directo a main):
   git checkout -B feat/MEGA-028-API-003
   git add <archivos_productivos_sin_agentscontext_ni_DS_Store>
   git commit -m "feat(MEGA-028-API-003): complete dev task"
   git push -u origin feat/MEGA-028-API-003
   ```
3. **Ejecuta el Bridge CLI** (actualiza la historia y habilita el handoff a QA):
   ```bash
   python3 .agentscontext/ma_bridge.py complete-dev --issue MEGA-028-API-003 --push
   ```
   *(Opcional telemetría: puedes incluir `<!-- ANTIGRAVITY_METRICS: model=<modelo>; duration_ms=<ms> -->` al final de `3_DEV_OUTPUT.md` o pasar `--model <modelo>` a `complete-dev`. También puedes usar 'Sincronizar Rama Git' o cargar `3_DEV_OUTPUT.md` en la web si usas modo híbrido)*