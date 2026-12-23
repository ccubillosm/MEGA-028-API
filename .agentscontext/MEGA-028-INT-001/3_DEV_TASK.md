# Orden de Trabajo para Agente Desarrollador (Google Antigravity)

**Iniciativa:** [MEGA-028-INT-001] Integrador E2E y Certificación del Portal Web
**Proyecto:** `MEGA-028-INT` | **Perfil Técnico:** `org1_e2e_integrator` (Integrador E2E & Certificación)
**Espacio de Trabajo (Repositorio):** `./`
**Estado:** 06_DEV_WORKING
**Reglas Obligatorias:** Lee y respeta `.antigravity/rules.md` (Específicas de org1_e2e_integrator)
**Contexto del Proyecto:** `./PROJECT_CONTEXT.md` (`sandboxes/MEGA-028-INT/PROJECT_CONTEXT.md`)

---

## 📦 CONTRATOS UPSTREAM INMUTABLES (SELLADOS VÍA CONSTELLATION BUS)
> Los siguientes contratos canónicos han sido sellados criptográficamente y montados en tu espacio de trabajo:

- **`contracts/auth_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-001`):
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
- **`contracts/invoices_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-002`):
  - **SHA-256 Canónico Esperado:** `092e1fb71b802978cf53af8dad4f54e732c592641010dbf2459ad26e3f404ae0`
  - **Estado Inyección:** `VALID`
  - **Regla Estricta (BR-01 / CU-EDGE-02):** Este archivo es de SOLO LECTURA. Cualquier alteración local romperá el hash SHA-256 e impedirá avanzar a Certificación QA. Tus componentes y aserciones deben consumir e integrarse estrictamente contra los endpoints, métodos, payloads y nombres de campos declarados exactamente en esta especificación.
  - **Especificación Exacta del Contrato (ÚNICA FUENTE DE VERDAD):**
```json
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
```
- **`contracts/support_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-003`):
  - **SHA-256 Canónico Esperado:** `3cf75d90cbeacbd5681f848d90a2a438f83e9e8a1e9b3ec076f08cd2adb6d6fb`
  - **Estado Inyección:** `VALID`
  - **Regla Estricta (BR-01 / CU-EDGE-02):** Este archivo es de SOLO LECTURA. Cualquier alteración local romperá el hash SHA-256 e impedirá avanzar a Certificación QA. Tus componentes y aserciones deben consumir e integrarse estrictamente contra los endpoints, métodos, payloads y nombres de campos declarados exactamente en esta especificación.
  - **Especificación Exacta del Contrato (ÚNICA FUENTE DE VERDAD):**
```json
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
"description": "Debe incluir al menos uno de los campos
... [contenido truncado]
```

---
## 🎯 Instrucciones de Ejecución Nodo Integrador E2E (`E2E_INTEGRATOR`)
1. Nota: Etapa de Arquitectura omitida en este perfil. Implementa directamente respetando el requerimiento funcional y directrices del proyecto.
2. Los servicios reales de la Mega-Épica ya están ensamblados en tu sandbox bajo `services/backend/`, `services/frontend/` y `contracts/`.
   - **Backend montado en `services/backend/`:** ['services/backend/PROJECT_CONTEXT.md', 'services/backend/app/__init__.py', 'services/backend/app/main.py', 'services/backend/app/routers/__init__.py', 'services/backend/app/routers/mega_028_api_001.py', 'services/backend/app/routers/mega_028_api_002.py', 'services/backend/app/routers/mega_028_api_003.py', 'services/backend/app/schemas/__init__.py', 'services/backend/app/schemas/mega_028_api_002.py', 'services/backend/app/schemas/mega_028_api_003.py', 'services/backend/app/services/__init__.py', 'services/backend/app/services/mega_028_api_002.py', 'services/backend/app/services/mega_028_api_003.py', 'services/backend/backend/__init__.py', 'services/backend/backend/auth/__init__.py', 'services/backend/backend/auth/router.py', 'services/backend/backend/auth/schemas.py', 'services/backend/backend/auth/service.py', 'services/backend/backend/invoices/__init__.py', 'services/backend/backend/invoices/pdf_generator.py', 'services/backend/backend/invoices/router.py', 'services/backend/backend/invoices/schemas.py', 'services/backend/backend/invoices/service.py', 'services/backend/contracts/.contracts_manifest.json', 'services/backend/contracts/auth_openapi.json']
   - **Frontend montado en `services/frontend/`:** ['services/frontend/.DS_Store', 'services/frontend/PROJECT_CONTEXT.md', 'services/frontend/app/__init__.py', 'services/frontend/app/main.py', 'services/frontend/app/routers/__init__.py', 'services/frontend/contracts/.contracts_manifest.json', 'services/frontend/contracts/auth_openapi.json', 'services/frontend/contracts/invoices_openapi.json', 'services/frontend/contracts/support_openapi.json', 'services/frontend/frontend/index.html', 'services/frontend/frontend/package-lock.json', 'services/frontend/frontend/package.json', 'services/frontend/frontend/postcss.config.js', 'services/frontend/frontend/src/App.tsx', 'services/frontend/frontend/src/__tests__/portal.test.tsx', 'services/frontend/frontend/src/__tests__/support.test.tsx', 'services/frontend/frontend/src/components/InvoiceDetailModal.tsx', 'services/frontend/frontend/src/components/PortalHeader.tsx', 'services/frontend/frontend/src/components/ProtectedRoute.tsx', 'services/frontend/frontend/src/components/TicketDetail.tsx', 'services/frontend/frontend/src/components/TicketForm.tsx', 'services/frontend/frontend/src/components/ToastContainer.tsx', 'services/frontend/frontend/src/context/AuthContext.tsx', 'services/frontend/frontend/src/index.css', 'services/frontend/frontend/src/main.tsx']
   - **Contratos montados en `contracts/`:** ['contracts/auth_openapi.json', 'contracts/invoices_openapi.json', 'contracts/support_openapi.json']
   - **Runtime Frontend detectado:** `static` (fixture `frontend_server`).
   - **SOLO LECTURA:** `services/backend/` y `services/frontend/` se re-ensamblan automáticamente desde los workers en cada corrida de QA. NO edites código dentro de `services/`; tus entregables son únicamente los tests E2E en `tests/`.
   - **Mapa AST de Rutas/Auth reales en `services/backend/`:**
     - `GET /health` _(app/main.py)_
     - `GET /` _(app/routers/mega_028_api_001.py)_
     - `GET /api/invoices` _(app/routers/mega_028_api_002.py)_
     - `GET /api/invoices/{id}` _(app/routers/mega_028_api_002.py)_
     - `GET /api/invoices/{id}/receipt` _(app/routers/mega_028_api_002.py)_
     - `POST /api/support/tickets` [JSON] _(app/routers/mega_028_api_003.py)_
     - `GET /api/support/tickets` _(app/routers/mega_028_api_003.py)_
     - `GET /api/support/tickets/{id}` _(app/routers/mega_028_api_003.py)_
     - `PATCH /api/support/tickets/{id}` [JSON] _(app/routers/mega_028_api_003.py)_
3. El arnés `tests/conftest.py` provee fixtures con **puertos efímeros dinámicos** (`http://127.0.0.1:<puerto_dinamico>`): `backend_server` y `frontend_server`. **PROHIBIDO** hardcodear puertos fijos (`127.0.0.1:8000`, `localhost:8000`, `127.0.0.1:5173`) o `BASE_BACKEND_URL` estáticos.
4. **TU ÚNICA RESPONSABILIDAD:** Escribe las pruebas Pytest en `tests/test_e2e_*.py` inyectando como parámetros **únicamente** los fixtures cuyos directorios existan en el inventario montado (ej. `def test_flujo(backend_server, frontend_server):`).
5. **CONTRATOS OPENAPI COMO ÚNICA FUENTE DE VERDAD:** Lee los archivos en `contracts/*.json` y usa **exclusivamente** las rutas, métodos y payloads declarados en ellos (ej. `/api/v1/status`). **PROHIBIDO** asumir o inventar endpoints genéricos como `/health` o `/ping` si no figuran en los contratos inyectados.
6. **VERIFICACIÓN OBLIGATORIA DE SINTAXIS:** Antes de entregar, valida que ningún archivo Python en `tests/test_e2e_*.py` contenga paréntesis, llaves o f-strings sin cerrar (tu código debe pasar `python -m py_compile` sin errores).
7. **PROHIBICIONES ABSOLUTAS:**
   - **PROHIBIDO** crear un backend o frontend paralelo (`main.py`, `app.py`, `index.html`, `src/App.tsx`) en la raíz del sandbox integrador.
   - **PROHIBIDO** sobrescribir `tests/conftest.py`.



---

### CONTEXTO DE DEPENDENCIAS UPSTREAM (CONTRATOS Y PLANES)

#### Predecesor: `MEGA-028-API-001` (MEGA-028-API · `09_DONE` · `CODE_MERGE`)

**ARCH_PLAN (`2B_IMPLEMENTATION_PLAN.md`):**
# MEGA-028-API-001 Plan de Implementación de Arquitectura

## 1. Diagrama de Secuencia (Mermaid.js)

```mermaid
sequenceDiagram
    participant Cliente as Cliente HTTP
    participant Router as Auth Router (/api/auth)
    participant Guard as JWT y RBAC Guard
    participant Service as AuthService
    participant Store as UserRepository (Bcrypt)

    %% Flujo 1: Login y emision de tokens JWT
    Note over Cliente,Store: Flujo 1 - Autenticacion (POST /api/auth/login)
    Cliente->>Router: POST /api/auth/login { email, password }
    activate Router
    Router->>Service: authenticate_user(email, password)
    activate Service
    Service->>Store: get_by_email(email)
    activate Store
    Store-->>Service: UserInDB o None
    deactivate Store
    Service->>Service: verify_password(password, hashed_password)
    deactivate Service
    deactivate Router

    alt Credenciales validas y usuario activo
        activate Router
        Router->>Service: issue_token_pair(user)
        activate Service
        Service-->>Router: TokenResponse (access_token, refresh_token, expires_in)
        deactivate Service
        Router-->>Cliente: 200 OK TokenResponse
        deactivate Router
    else Usuario inexistente o contrasena invalida
        activate Router
        Router-->>Cliente: 401 Unauthorized ErrorResponse (Credenciales invalidas)
        deactivate Router
    end

    %% Flujo 2: Consulta de perfil autenticado
    Note over Cliente,Store: Flujo 2 - Perfil autenticado (GET /api/auth/me)
    Cliente->>Router: GET /api/auth/me [Authorization: Bearer access_token]
    activate Router
    Router->>Guard: get_current_user(credentials)
    activate Guard
    Guard->>Service: decode_token(token, expected_type='acc
... [truncado]

**PO_SPEC (`1_PO_SPEC.md`):**
# MEGA-028-API-001 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Esta iniciativa tiene como objetivo implementar el servicio backend de autenticación basado en JSON Web Tokens (JWT), estableciendo contratos base de la API mediante OpenAPI. Proporciona una capa de seguridad robusta con hashing de contraseñas y control de acceso basado en roles (`cliente`, `soporte`), garantizando que los servicios expuestos cumplan con estándares de calidad, seguridad y testabilidad mediante Pytest.

**Alcance:**
- Desarrollo de endpoints de autenticación (`/login`, `/refresh`, `/me`).
- Implementación de seguridad con Bearer JWT y validación estricta de roles.
- Generación y publicación del contrato OpenAPI (`auth_op
... [truncado]

#### Predecesor: `MEGA-028-API-002` (MEGA-028-API · `09_DONE` · `CODE_MERGE`)

**ARCH_PLAN (`2B_IMPLEMENTATION_PLAN.md`):**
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
        Router-->>Cliente: 422 Unprocessable Entity ErrorRespo
... [truncado]

**PO_SPEC (`1_PO_SPEC.md`):**
# MEGA-028-API-002 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Esta iniciativa consiste en el desarrollo e implementación del backend para la consulta de facturas y la descarga de comprobantes en formato PDF, integrado bajo una arquitectura de Desarrollo Impulsado por Especificaciones (Spec-Driven Development). Su propuesta de valor es dotar a los usuarios autenticados de un canal seguro, eficiente y estandarizado para la gestión y obtención de sus comprobantes fiscales y de pago, cumpliendo con estrictos estándares de seguridad basados en JWT y contratos OpenAPI.

**Alcance:**
- Desarrollo de endpoints RESTful para consulta paginada con filtros y obtención de detalles/PDFs.
- Validación estricta d
... [truncado]

#### Predecesor: `MEGA-028-API-003` (MEGA-028-API · `09_DONE` · `CODE_MERGE`)

**ARCH_PLAN (`2B_IMPLEMENTATION_PLAN.md`):**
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
    Note over Clie
... [truncado]

**PO_SPEC (`1_PO_SPEC.md`):**
# MEGA-028-API-003 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Implementación del servicio backend para el panel de soporte técnico, permitiendo la creación, consulta filtrada, respuesta y cierre de tickets. Esta iniciativa busca estandarizar la atención al cliente mediante una API robusta y documentada, garantizando la trazabilidad y el control de acceso estricto basado en roles (Cliente vs. Agente de Soporte) mediante tokens JWT. El alcance incluye los endpoints definidos en el contrato OpenAPI, la lógica de negocio en servicios y la cobertura completa de pruebas automatizadas con Pytest.

## 2. Historia de Usuario (Formato INVEST)
**Como** usuario del sistema (Cliente o Agente de Soporte)
**Quie
... [truncado]

#### Predecesor: `MEGA-028-WEB-001` (MEGA-028-WEB · `09_DONE` · `CODE_MERGE`)

**ARCH_PLAN (`2B_IMPLEMENTATION_PLAN.md`):**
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
... [truncado]

**PO_SPEC (`1_PO_SPEC.md`):**
# MEGA-028-WEB-001 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Desarrollo de la aplicación frontend base utilizando React y TypeScript para el portal de clientes. El alcance incluye la implementación de un cliente API tipado basado en especificaciones OpenAPI, un flujo de autenticación seguro con manejo de tokens Bearer, rutas protegidas, un módulo de consulta de facturas con filtros avanzados por fecha y estado, y la funcionalidad de descarga de comprobantes en formato PDF con gestión de estados transitorios (carga y error). Queda estrictamente fuera de alcance la interfaz del panel de soporte y cualquier modificación a los contratos de backend existentes.

## 2. Historia de Usuario (Formato INVEST)
**C
... [truncado]

#### Predecesor: `MEGA-028-WEB-002` (MEGA-028-WEB · `09_DONE` · `CODE_MERGE`)

**ARCH_PLAN (`2B_IMPLEMENTATION_PLAN.md`):**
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

    %% Flujo 2: Creacion de ticket con validacion estricta en clien
... [truncado]

**PO_SPEC (`1_PO_SPEC.md`):**
# MEGA-028-WEB-002 Especificación de Producto (PO Spec)

## 1. Resumen Ejecutivo y Alcance
Desarrollo del módulo frontend para el Panel de Soporte integrado en el portal existente, consumiendo los contratos de API especificados en `auth_openapi.json` y `support_openapi.json`. 

El alcance incluye la gestión de tipos basados en contratos, un servicio tipado para llamadas HTTP reutilizando el token de autenticación Bearer existente, la implementación del formulario de creación de tickets, una tabla de visualización con filtros por estado, la vista de detalle con historial de interacciones, y la capacidad de responder o cerrar tickets en función de los permisos del rol autenticado. Quedan excluidos explícitamente la reimplementa
... [truncado]

---

## FASE FINAL DE DESARROLLO: HANDOFF OBLIGATORIO A QA (PROHIBIDO CERRAR INICIATIVA)

**IMPORTANTE:** NO ejecutes ningún script que marque la iniciativa como `COMPLETED` ni corras el antiguo `qa_agent.py` automático. Tu trabajo en esta etapa de Desarrollo termina dejando preparado el entorno y el prompt dinámico para la etapa de **QA en Antigravity**.

Cuando hayas terminado de implementar y compilar el código en `./`, ejecuta obligatoriamente estos 2 pasos finales:

### PASO 1: Generar el archivo `.agentscontext/MEGA-028-INT-001/4_QA_TASK.md`
Basándote en el código real que acabas de escribir (nombres exactos de archivos, rutas, endpoints, selectores DOM/HTML o direcciones de memoria/subrutinas ASM) y cruzándolo con los contratos disponibles:
- Requerimiento Crudo (PO omitido en este perfil): "Objetivo: Integrar todos los servicios backend y módulos frontend del portal web y certificar flujos E2E completos.
Archivos: e2e/docker-compose.yml, e2e/tests/portal.spec.ts, e2e/fixtures/seed_data.py, e2e/README.md.
Criterios:
- Orquestar servicios de autenticación, facturas, soporte y portal React verificando conectividad.
- Validar flujo E2E de login, consulta filtrada de facturas y descarga real de comprobante PDF.
- Validar flujo E2E de creación, seguimiento y respuesta de tickets en el panel de soporte.
- Verificar cumplimiento de contratos OpenAPI y emitir reporte final de certificación.
No hacer: No introducir nuevas funcionalidades fuera del alcance definido."
- `./PROJECT_CONTEXT.md`

Crea el archivo `.agentscontext/MEGA-028-INT-001/4_QA_TASK.md` con la siguiente estructura exacta (rellenando las secciones entre corchetes con los datos reales de tu implementación):

```markdown
# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-INT-001
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `.agentscontext/MEGA-028-INT-001`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, diseñar y escribir las pruebas automatizadas en la tecnología correspondiente al proyecto, ejecutarlas en la terminal y registrar el veredicto certificando el Definition of Done (DoD).

## 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
[LISTAR AQUÍ LOS ARCHIVOS CREADOS/MODIFICADOS EN `./`, SUS FUNCIONES, ENDPOINTS, SELECTORES UI O SUBRUTINAS PRINCIPALES Y CÓMO SE COMPILA/EJECUTA LA APLICACIÓN]

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` y los contratos en `.agentscontext/MEGA-028-INT-001/`. Debes escribir y ejecutar en `./` una suite de pruebas automatizadas en la tecnología nativa del proyecto que valide:

1. **Pruebas Funcionales de Casos de Uso:**
   [DETALLAR AQUÍ CADA CRITERIO DE ACEPTACIÓN Y QUÉ FUNCIÓN/RUTA/INTERACCIÓN REAL DEL CÓDIGO DEBE PROBAR EL TEST]

2. **Pruebas de Paridad Visual y Diseño:**
   [DETALLAR AQUÍ QUÉ COMPONENTES O LAYOUT DEBEN VERIFICARSE, O INDICAR 'N/A' SI UX/UI FUE OMITIDO]

3. **Pruebas de Arquitectura y Anti-Stubs:**
   [DETALLAR AQUÍ CONTRATOS, MANEJO DE ERRORES Y AUSENCIA DE STUBS, O INDICAR 'N/A' SI ARCH FUE OMITIDO]

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
   - Validar conformidad estricta contra `contracts/auth_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).
   - Validar conformidad estricta contra `contracts/invoices_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).
   - Validar conformidad estricta contra `contracts/support_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Escribe el archivo de pruebas** dentro de `./tests/` (o la ruta de tests del proyecto).
2. **Ejecuta las pruebas en la terminal del IDE** y captura la salida real (`stdout`, `stderr` y `exit_code`).
3. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados en `./`.
4. **Genera el archivo `.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json`** respetando estrictamente el esquema JSON oficial y un resumen legible en `.agentscontext/MEGA-028-INT-001/QA_REPORT.txt`.
   - **Regla de Oro:** Si al menos 1 test falla o si cualquier DoD activo incumple un requisito, `overall_status` DEBE ser `"REJECTED"`.
5. **Cierre y envío del reporte QA:** Si creaste o ajustaste pruebas productivas, haz `git add <tests> && git commit -m "test(MEGA-028-INT-001): suite de verificación QA" && git push origin main` (nunca agregues `.agentscontext/` ni `.DS_Store`). Tras generar `.agentscontext/MEGA-028-INT-001/4_QA_REPORT.json`, ejecuta:
   ```bash
   python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-INT-001
   ```
   (o registra el resultado en la pestaña QA de la plataforma web). Al aprobarse (`PASSED`), la iniciativa se promoverá a `08_PR_REVIEW` con Pull Request si el proyecto tiene repositorio Git.
```

### PASO 2: Notificar Entrega de Desarrollo (Modo Híbrido / Laboratorio)
Puedes utilizar cualquiera de las siguientes vías habilitadas:

- **Opción CLI Bridge (`BRIDGE_CLI`):**
  Asegura `.agentscontext/MEGA-028-INT-001/3_DEV_OUTPUT.md` con el resumen técnico real de archivos y pruebas, y ejecuta en tu terminal:
  ```bash
  python3 .agentscontext/ma_bridge.py complete-dev --issue MEGA-028-INT-001 --push
  ```

- **Opción Rama Git (`GIT_BRANCH`):**
  Asegura `.agentscontext/MEGA-028-INT-001/3_DEV_OUTPUT.md` (excluye `.agentscontext/`, `.antigravity/`, `PROJECT_CONTEXT.md` y `.DS_Store` del commit; **PROHIBIDO** hacer `git push` directo a `main`) y ejecuta:
  ```bash
  git checkout -b main 2>/dev/null || git checkout main
  git add <archivos_de_codigo>
  git commit -m "feat(MEGA-028-INT-001): complete dev task"
  git push -u origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma web para certificar)*

- **Opción Manual (`MANUAL_ZIP`):**
  Copia o sube el contenido de `.agentscontext/MEGA-028-INT-001/3_DEV_OUTPUT.md` en la pestaña de Desarrollo de la plataforma web.

*(Retrocompatibilidad terminal local: `python orchestrator.py --handoff-qa MEGA-028-INT-001`)*