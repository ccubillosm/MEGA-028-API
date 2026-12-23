# Orden de Trabajo para Agente Desarrollador (Google Antigravity)

**Iniciativa:** [MEGA-028-WEB-002] Frontend Módulo Panel de Soporte
**Proyecto:** `MEGA-028-WEB` | **Perfil Técnico:** `org1_frontend_react_vite` (Frontend Web (React + TS))
**Espacio de Trabajo (Repositorio):** `./`
**Estado:** 06_DEV_WORKING
**Reglas Obligatorias:** Lee y respeta `.antigravity/rules.md` (Específicas de org1_frontend_react_vite)
**Contexto del Proyecto:** `./PROJECT_CONTEXT.md` (`sandboxes/MEGA-028-WEB/PROJECT_CONTEXT.md`)

---

## 📦 CONTRATOS UPSTREAM INMUTABLES (SELLADOS VÍA CONSTELLATION BUS)
> Los siguientes contratos canónicos han sido sellados criptográficamente y montados en tu espacio de trabajo:

- **`services/MEGA-028-WEB-002/contracts/auth_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-001`):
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
- **`services/MEGA-028-WEB-002/contracts/support_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-003`):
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
## 🎯 Instrucciones de Ejecución Frontend (Web SPA)
1. Lee la especificación funcional y criterios de aceptación: `.agentscontext/MEGA-028-WEB-002/1_PO_SPEC.md`.
2. Lee detalladamente el plan de arquitectura: `.agentscontext/MEGA-028-WEB-002/2B_IMPLEMENTATION_PLAN.md`.
3. Revisa la especificación UX/UI técnica y matriz `data-testid`: `.agentscontext/MEGA-028-WEB-002/2A_UXUI_SPEC.md`.
   - Inspecciona el prototipo interactivo: `.agentscontext/MEGA-028-WEB-002/UI_PROTOTYPE.html`.
4. Consulta el contexto del proyecto en: `./PROJECT_CONTEXT.md` (**FRONTERA DE ALCANCE:** implementa únicamente el alcance de `MEGA-028-WEB-002` según `1_PO_SPEC.md` y `2B_IMPLEMENTATION_PLAN.md`, sin adelantar servicios ni pantallas de iniciativas futuras).
5. Implementa la solución dentro del directorio raíz del repositorio (`./`) (en `index.html` u otros archivos que el plan indique).
6. **CONFIGURACIÓN TYPESCRIPT / VITE VÁLIDA (si aplica frontend):** Si usas `import.meta.env`, incluye `src/vite-env.d.ts` con `/// <reference types="vite/client" />`. En `tsconfig.json`, no referencies `./tsconfig.node.json` a menos que también crees ese archivo en el proyecto, y usa opciones válidas de `tsc` (ej. `noFallthroughCasesInSwitch`).
7. **IMPORTANTE (`data-testid` si aplica UI):** Preserva todos los atributos `data-testid` que figuran en la matriz de trazabilidad exclusivamente en elementos HTML del DOM (ej: `<h1 data-testid="...">`), NUNCA dentro de bloques o reglas de CSS.
6. **CONECTIVIDAD REAL CON BACKEND (PROHIBIDO MOCKS):**
   - **PROHIBIDO** usar `setTimeout`, arreglos `mockOrders`/`mockData` en `src/services/*` o tokens simulados (`mock-jwt-token`).
   - **PROHIBIDO** usar dominios ficticios como `https://api.finpay.local`.
   - Configura `const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'` y proxy `/api` en `vite.config.ts` hacia `http://127.0.0.1:8000`.
   - Cada servicio en `src/services/*` DEBE invocar las rutas exactas de los contratos OpenAPI en `./contracts/*.json` usando `fetch` o `axios`.



---

### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# MEGA-028-WEB-002 Plan de Implementación de Arquitectura\n## 1. Diagrama de Secuencia (Mermaid.js)\nsequenceDiagram\nparticipant Usuario as Usuario (Cliente o Soporte)", "sections": [{"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "API_CONTRACTS", "chunk_indices": [1], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [9], "es_contrato_exacto": true}, {"seccion": "3. Reglas de Negocio (Business Rules)", "chunk_count": 2, "section_key": "BUSINESS_RULES", "chunk_indices": [2, 3], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [4], "es_contrato_exacto": true}, {"seccion": "1. Sistema de Diseño, Paleta y Tokens (Light & Dark Mode — WCAG 2.1 AA)", "chunk_count": 1, "section_key": "DESIGN_TOKENS", "chunk_indices": [0], "es_contrato_exacto": true}, {"seccion": "5. Tabla Obligatoria de Selectores `data-testid`", "chunk_count": 1, "section_key": "DATA_TESTIDS", "chunk_indices": [6], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "ARCH_PLAN": {"v": 1, "author": "HUMANO_MANUAL"}, "UXUI_SPEC": {"v": 1, "author": "HUMANO_MANUAL"}, "UI_PROTOTYPE": {"v": 1, "author": "HUMANO_MANUAL"}}, "issue_key": "MEGA-028-WEB-002", "updated_at": "2026-12-23T02:15:09.952993+00:00", "initiative_id": 103, "schema_version": "2.0.0", "completed_stages": ["ARCH", "PO", "UXUI"], "etapa_completada": "ARCH"}
```

### SECCIONES CONTRACTUALES EXACTAS
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** usuario autenticado del portal (Cliente o Agente de Soporte)
**Quiero** acceder a un panel de soporte integrado en el frontend
**Para** crear, consultar, filtrar, responder y cerrar tickets de soporte de manera eficiente y segura, sin salir de la plataforma.

#### [PO:ACCEPTANCE_CRITERIA]
## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)  
```gherkin
Feature: Gestión de Panel de Soporte en el Portal Web
  Como usuario del portal
  Quiero interactuar con el módulo de soporte frontend
  Para gestionar mis solicitudes de ayuda cumpliendo con las reglas de negocio y contratos OpenAPI

  Scenario: Creación exitosa de un ticket de soporte (Happy Path)
    Given que el usuario está autenticado en el portal con un token Bearer válido
    And se encuentra en la ruta "/support" visualizando "SupportPage.tsx"
    When completa el formulario "TicketForm.tsx" con Asunto "Error de acceso", Categoría "Técnico" y Mensaje "No puedo ingresar al módulo de pagos desde esta mañana"
    And hace clic en el botón "Enviar Ticket"
    Then el sistema realiza una petición HTTP POST tipada según "support_openapi.json" incluyendo el token Bearer
    And el ticket se crea exitosamente mostrando un mensaje de confirmación en pantalla
    And el nuevo ticket aparece listado en la tabla de tickets del usuario

  Scenario: Validación de campos obligatorios en la creación de tickets (Edge Case 1)
    Given que el usuario se encuentra en el componente "TicketForm.tsx"
    When intenta enviar el formulario dejando el campo "Asunto" vacío y el "Mensaje" con menos de 20 caracteres
    Then el sistema bloquea el envío de la petición HTTP
    And muestra mensajes de error inline indicando que el asunto es obligatorio y el mensaje debe tener al menos 20 caracteres

  Scenario: Restricción de permisos para cerrar tickets según el rol (Edge Case 2)
    Given que el usuario autenticado tiene el rol de Cliente estándar (sin privilegios de agente)
    When accede al detalle de un ticket abierto en "TicketDetail.tsx"
    Then el botón o acción para "Cerrar Ticket" no se renderiza en la interfaz
    And el sistema previene cualquier intento de consumir el endpoint de cierre de ticket

  Scenario: Accesibilidad y navegación por teclado en el Panel de Soporte (Requisito No Funcional)
    Given que el usuario accede al panel de soporte "SupportPage.tsx" utilizando un lector de pantalla o navegación por teclado
    When navega a través de la tabla de tickets y el formulario utilizando la tecla Tab
    Then todos los elementos interactivos, filtros, campos de entrada y botones deben poseer etiquetas ARIA descriptivas y un indicador visual de foco claro cumpliendo con las directrices WCAG 2.1 AA
```

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
* **BR-01: Autenticación de Solicitudes (Bearer Token):** Todas las peticiones HTTP realizadas desde `supportApi.ts` hacia el backend deben inyectar automáticamente el token Bearer vigente obtenido desde el `AuthContext` existente en el header `Authorization`.
* **BR-02: Validación Estricta del Formulario de Tickets:** El formulario `TicketForm.tsx` no permitirá el envío si el campo "Asunto" está vacío o excede los 100 caracteres, si la "Categoría" no es seleccionada de una lista predefinida en el esquema, o si el "Mensaje" principal tiene menos de 20 caracteres.

* **BR-03: Control de Acceso por Roles para Acciones:** La opción para "Cerrar Ticket" solo estará habilitada visualmente y permitida a nivel funcional para usuarios con rol de Agente (`ROLE_SUPPORT_AGENT` o superior). Los clientes solo podrán crear tickets, visualizarlos y responderlos.
* **BR-04: Sincronización y Tipado con OpenAPI:** Los modelos de datos y los métodos del cliente HTTP deben derivar estrictamente de las especificaciones definidas en `support_openapi.json`, prohibiendo el uso de tipos `any` o interfaces ad-hoc no validadas contra el contrato.

#### [UXUI:DATA_TESTIDS]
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

#### [UXUI:DESIGN_TOKENS]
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

#### [ARCH:API_CONTRACTS]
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

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Creación exitosa de un ticket de soporte (Happy Path) | `support-page`, `ticket-form`, `ticket-asunto-input`, `ticket-categoria-select`, `ticket-mensaje-input`, `ticket-submit-btn`, `toast-container`, `toast-success`, `tickets-table`, `ticket-row-{id}`, `ticket-status-{id}` | Usuario autenticado en `/support` completa Asunto `"Error de acceso"`, Categoría `"tecnico"` ("Técnico") y Mensaje >= 20 caracteres y pulsa `ticket-submit-btn` (`TicketForm.handleSubmit` -> `supportApi.createSupportTicket`) | Se envía `POST /api/support/tickets` con header `Authorization: Bearer ...` y cuerpo `TicketCreateRequest` (`asunto`, `categoria`, `descripcion`); se muestra `toast-success`, se resetea el formulario y el ticket aparece en `tickets-table` con estado `abierto` |
| Validación de campos obligatorios en la creación de tickets (Edge Case 1) | `ticket-form`, `ticket-asunto-input`, `ticket-asunto-error`, `ticket-categoria-select`, `ticket-categoria-error`, `ticket-mensaje-input`, `ticket-mensaje-error`, `ticket-submit-btn` | Usuario deja Asunto vacío y escribe un Mensaje menor a 20 caracteres y pulsa `ticket-submit-btn` (`validateTicketForm`) | Se bloquea cualquier llamada HTTP (`fetch` no se invoca); se renderizan `ticket-asunto-error` ("El asunto es obligatorio.") y `ticket-mensaje-error` ("El mensaje debe tener al menos 20 caracteres.") con `role="alert"` y `aria-invalid="true"` |
| Restricción de permisos para cerrar tickets según el rol (Edge Case 2) | `support-role-badge`, `ticket-view-btn-{id}`, `ticket-detail-panel`, `ticket-detail-status`, `ticket-reply-form`, `ticket-close-btn` (ausente en DOM), `ticket-status-select` (ausente en DOM) | Usuario con rol `cliente` selecciona un ticket abierto en `TicketDetail.tsx` (`isSupportAgent('cliente') === false`) | `ticket-close-btn` y `ticket-status-select` no existen en el DOM; `closeSupportTicket` bloquea programáticamente el consumo del endpoint `PATCH` con `estado: 'cerrado'` lanzando `ApiError(403)` |
| Accesibilidad y navegación por teclado en el Panel de Soporte (Requisito No Funcional) | `support-page`, `theme-toggle-btn`, `ticket-filter-status`, `ticket-filter-reset-btn`, `ticket-view-btn-{id}`, `ticket-asunto-input`, `ticket-categoria-select`, `ticket-mensaje-input`, `ticket-submit-btn`, `ticket-reply-input`, `ticket-reply-submit-btn` | Usuario navega secuencialmente con tecla `Tab` entre filtro, tabla, `TicketForm` y `TicketDetail` | Todos los controles tienen `<label htmlFor>` o `aria-label` descriptivo, `aria-required`/`aria-invalid`/`aria-describedby` correctos, foco visible (`focus-ring` WCAG 2.1 AA) y orden de tabulación lógico |
| Filtrado por estado, historial de respuestas y cierre por agente (Criterios de alcance y BR-03) | `ticket-filter-status`, `ticket-filter-reset-btn`, `tickets-loading-state`, `tickets-empty-state`, `ticket-detail-history`, `ticket-reply-item-{id}`, `ticket-reply-input`, `ticket-reply-error`, `ticket-reply-submit-btn`, `ticket-status-select`, `ticket-close-btn`, `ticket-closed-notice`, `toast-error` | Cambio en `ticket-filter-status` (`listSupportTickets(estado)`), envío en `ticket-reply-form` (`replyToSupportTicket`) o clic en `ticket-close-btn` con rol `soporte` (`closeSupportTicket`) | Filtra invocando `GET /api/support/tickets?estado=...`; agrega respuesta a `ticket-detail-history`; al cerrar (rol `soporte`) actualiza estado a `cerrado`, muestra `ticket-closed-notice` y oculta acciones de edición |

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:PO:GENERAL" sensitivity="INTERNAL">
# MEGA-028-WEB-002 Especificación de Producto (PO Spec)  
## 1. Resumen Ejecutivo y Alcance
Desarrollo del módulo frontend para el Panel de Soporte integrado en el portal existente, consumiendo los contratos de API especificados en `auth_openapi.json` y `support_openapi.json`.  
El alcance incluye la gestión de tipos basados en contratos, un servicio tipado para llamadas HTTP reutilizando el token de autenticación Bearer existente, la implementación del formulario de creación de tickets, una tabla de visualización con filtros por estado, la vista de detalle con historial de interacciones, y la capacidad de responder o cerrar tickets en función de los permisos del rol autenticado. Quedan excluidos explícitamente la reimplementación de `AuthContext`, pantallas de login y módulos de facturas.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`frontend/src/services/api.ts`** *(Modificar — mínimo y retrocompatible)*: Exportar la función interna autenticada `requestJson` (o un helper equivalente que ya inyecta `Authorization: Bearer`, maneja refresh `401` y lanza `ApiError`) para que `supportApi.ts` la reutilice directamente sin duplicar lógica de autenticación.
* **`frontend/src/services/supportApi.ts`** *(Crear)*: Servicio HTTP tipado para el módulo de soporte (`listSupportTickets`, `createSupportTicket`, `getSupportTicketById`, `replyToSupportTicket`, `updateSupportTicketStatus`, `closeSupportTicket`) consumiendo exclusivamente las rutas de `support_openapi.json` y aplicando guarda funcional RBAC en acciones exclusivas de agente.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-WEB/  
* **`frontend/src/types/support.ts`** *(Crear)*: Define los tipos estrictos derivados de `support_openapi.json` (`TicketStatus`, `TICKET_CATEGORIES`, `TicketCategory`, `TicketCreateRequest`, `TicketUpdateRequest`, `TicketReply`, `TicketSummary`, `TicketDetail`, `TicketListResponse`, `TicketFormErrors`) y el helper RBAC `isSupportAgent(role)`.
* **`frontend/src/types/contracts.ts`** *(Modificar)*: Reexportar todos los tipos de `./support` sin alterar ninguna interfaz existente de `auth_openapi.json` ni `invoices_openapi.json`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
2. **Definir los tipos OpenAPI de soporte (`frontend/src/types/support.ts` y `frontend/src/types/contracts.ts`):**
* Crear `frontend/src/types/support.ts` con todas las interfaces y constantes de la Sección 2.1 más `isSupportAgent(role?: UserRole): boolean`.
* Agregar `export * from './support';` en `frontend/src/types/contracts.ts`.  
3. **Exponer el helper HTTP autenticado y construir `frontend/src/services/supportApi.ts`:**
* En `frontend/src/services/api.ts`, exportar `requestJson` (si actualmente es privada) manteniendo exactamente su firma y comportamiento existente.
* Crear `frontend/src/services/supportApi.ts` importando `requestJson` y `ApiError` desde `./api`, implementando:
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`frontend/src/pages/SupportPage.tsx`** *(Crear)*: Página principal de la ruta protegida `/support` que integra `PortalHeader`, insignia de rol (`support-role-badge`), `TicketForm`, tabla filtrable por estado (`ticket-filter-status`, `ticket-filter-reset-btn`, `tickets-loading-state`, `tickets-empty-state`, `tickets-table`), `TicketDetail` y `ToastContainer`.
* **`frontend/src/components/PortalHeader.tsx`** *(Modificar — mínimo y retrocompatible)*: Agregar barra de navegación accesible con enlaces `<Link>` a `/invoices` ("Facturas") y `/support` ("Soporte") indicando ruta activa (`aria-current="page"`), manteniendo intactos `portal-header`, `user-profile-badge`, `theme-toggle-btn` y `logout-btn` para preservar compatibilidad total con `portal.test.tsx`.
</untrusted_reference_doc>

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

---

> **Advertencia Greenfield Incremental (`OVER_BUDGET`):** El código base actual (36 archivos, 300.4 KB) supera el límite de 40 KB para inyección automática en modo `GREENFIELD`. No se volcará el código completo en el prompt; se recomienda migrar el proyecto a modo **`BROWNFIELD`** con Git para trabajar con Cartographer y parches quirúrgicos.

## FASE FINAL DE DESARROLLO: HANDOFF OBLIGATORIO A QA (PROHIBIDO CERRAR INICIATIVA)

**IMPORTANTE:** NO ejecutes ningún script que marque la iniciativa como `COMPLETED` ni corras el antiguo `qa_agent.py` automático. Tu trabajo en esta etapa de Desarrollo termina dejando preparado el entorno y el prompt dinámico para la etapa de **QA en Antigravity**.

Cuando hayas terminado de implementar y compilar el código en `./`, ejecuta obligatoriamente estos 2 pasos finales:

### PASO 1: Generar el archivo `.agentscontext/MEGA-028-WEB-002/4_QA_TASK.md`
Basándote en el código real que acabas de escribir (nombres exactos de archivos, rutas, endpoints, selectores DOM/HTML o direcciones de memoria/subrutinas ASM) y cruzándolo con los contratos disponibles:
- `.agentscontext/MEGA-028-WEB-002/1_PO_SPEC.md`
- `.agentscontext/MEGA-028-WEB-002/2A_UXUI_SPEC.md` y `.agentscontext/MEGA-028-WEB-002/UI_PROTOTYPE.html`
- `.agentscontext/MEGA-028-WEB-002/2B_IMPLEMENTATION_PLAN.md`
- `./PROJECT_CONTEXT.md`

Crea el archivo `.agentscontext/MEGA-028-WEB-002/4_QA_TASK.md` con la siguiente estructura exacta (rellenando las secciones entre corchetes con los datos reales de tu implementación):

```markdown
# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-WEB-002
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `.agentscontext/MEGA-028-WEB-002`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, diseñar y escribir las pruebas automatizadas en la tecnología correspondiente al proyecto, ejecutarlas en la terminal y registrar el veredicto certificando el Definition of Done (DoD).

## 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
[LISTAR AQUÍ LOS ARCHIVOS CREADOS/MODIFICADOS EN `./`, SUS FUNCIONES, ENDPOINTS, SELECTORES UI O SUBRUTINAS PRINCIPALES Y CÓMO SE COMPILA/EJECUTA LA APLICACIÓN]

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` y los contratos en `.agentscontext/MEGA-028-WEB-002/`. Debes escribir y ejecutar en `./` una suite de pruebas automatizadas en la tecnología nativa del proyecto que valide:

1. **Pruebas Funcionales de Casos de Uso:**
   [DETALLAR AQUÍ CADA CRITERIO DE ACEPTACIÓN Y QUÉ FUNCIÓN/RUTA/INTERACCIÓN REAL DEL CÓDIGO DEBE PROBAR EL TEST]

2. **Pruebas de Paridad Visual y Diseño:**
   [DETALLAR AQUÍ QUÉ COMPONENTES O LAYOUT DEBEN VERIFICARSE, O INDICAR 'N/A' SI UX/UI FUE OMITIDO]

3. **Pruebas de Arquitectura y Anti-Stubs:**
   [DETALLAR AQUÍ CONTRATOS, MANEJO DE ERRORES Y AUSENCIA DE STUBS, O INDICAR 'N/A' SI ARCH FUE OMITIDO]

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
   - Validar conformidad estricta contra `services/MEGA-028-WEB-002/contracts/auth_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).
   - Validar conformidad estricta contra `services/MEGA-028-WEB-002/contracts/support_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Escribe el archivo de pruebas** dentro de `./tests/` (o la ruta de tests del proyecto).
2. **Ejecuta las pruebas en la terminal del IDE** y captura la salida real (`stdout`, `stderr` y `exit_code`).
3. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados en `./`.
4. **Genera el archivo `.agentscontext/MEGA-028-WEB-002/4_QA_REPORT.json`** respetando estrictamente el esquema JSON oficial y un resumen legible en `.agentscontext/MEGA-028-WEB-002/QA_REPORT.txt`.
   - **Regla de Oro:** Si al menos 1 test falla o si cualquier DoD activo incumple un requisito, `overall_status` DEBE ser `"REJECTED"`.
5. **Cierre y envío del reporte QA:** Si creaste o ajustaste pruebas productivas, haz `git add <tests> && git commit -m "test(MEGA-028-WEB-002): suite de verificación QA" && git push origin main` (nunca agregues `.agentscontext/` ni `.DS_Store`). Tras generar `.agentscontext/MEGA-028-WEB-002/4_QA_REPORT.json`, ejecuta:
   ```bash
   python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-WEB-002
   ```
   (o registra el resultado en la pestaña QA de la plataforma web). Al aprobarse (`PASSED`), la iniciativa se promoverá a `08_PR_REVIEW` con Pull Request si el proyecto tiene repositorio Git.
```

### PASO 2: Notificar Entrega de Desarrollo (Modo Híbrido / Laboratorio)
Puedes utilizar cualquiera de las siguientes vías habilitadas:

- **Opción CLI Bridge (`BRIDGE_CLI`):**
  Asegura `.agentscontext/MEGA-028-WEB-002/3_DEV_OUTPUT.md` con el resumen técnico real de archivos y pruebas, y ejecuta en tu terminal:
  ```bash
  python3 .agentscontext/ma_bridge.py complete-dev --issue MEGA-028-WEB-002 --push
  ```

- **Opción Rama Git (`GIT_BRANCH`):**
  Asegura `.agentscontext/MEGA-028-WEB-002/3_DEV_OUTPUT.md` (excluye `.agentscontext/`, `.antigravity/`, `PROJECT_CONTEXT.md` y `.DS_Store` del commit; **PROHIBIDO** hacer `git push` directo a `main`) y ejecuta:
  ```bash
  git checkout -b main 2>/dev/null || git checkout main
  git add <archivos_de_codigo>
  git commit -m "feat(MEGA-028-WEB-002): complete dev task"
  git push -u origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma web para certificar)*

- **Opción Manual (`MANUAL_ZIP`):**
  Copia o sube el contenido de `.agentscontext/MEGA-028-WEB-002/3_DEV_OUTPUT.md` en la pestaña de Desarrollo de la plataforma web.

*(Retrocompatibilidad terminal local: `python orchestrator.py --handoff-qa MEGA-028-WEB-002`)*