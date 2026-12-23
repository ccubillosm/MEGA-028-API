# Orden de Trabajo para Agente Desarrollador (Google Antigravity)

**Iniciativa:** [MEGA-028-WEB-001] Frontend Portal Base, Login, Facturas y Comprobantes
**Proyecto:** `MEGA-028-WEB` | **Perfil Técnico:** `org1_frontend_react_vite` (Frontend Web (React + TS))
**Espacio de Trabajo (Repositorio):** `./`
**Estado:** 06_DEV_WORKING
**Reglas Obligatorias:** Lee y respeta `.antigravity/rules.md` (Específicas de org1_frontend_react_vite)
**Contexto del Proyecto:** `./PROJECT_CONTEXT.md` (`sandboxes/MEGA-028-WEB/PROJECT_CONTEXT.md`)

---

## 📦 CONTRATOS UPSTREAM INMUTABLES (SELLADOS VÍA CONSTELLATION BUS)
> Los siguientes contratos canónicos han sido sellados criptográficamente y montados en tu espacio de trabajo:

- **`services/MEGA-028-WEB-001/contracts/auth_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-001`):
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
- **`services/MEGA-028-WEB-001/contracts/invoices_openapi.json`** (`OPENAPI_3_1` v1.0.0, Producido por `MEGA-028-API-002`):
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

---
## 🎯 Instrucciones de Ejecución Frontend (Web SPA)
1. Lee la especificación funcional y criterios de aceptación: `.agentscontext/MEGA-028-WEB-001/1_PO_SPEC.md`.
2. Lee detalladamente el plan de arquitectura: `.agentscontext/MEGA-028-WEB-001/2B_IMPLEMENTATION_PLAN.md`.
3. Revisa la especificación UX/UI técnica y matriz `data-testid`: `.agentscontext/MEGA-028-WEB-001/2A_UXUI_SPEC.md`.
   - Inspecciona el prototipo interactivo: `.agentscontext/MEGA-028-WEB-001/UI_PROTOTYPE.html`.
4. Consulta el contexto del proyecto en: `./PROJECT_CONTEXT.md` (**FRONTERA DE ALCANCE:** implementa únicamente el alcance de `MEGA-028-WEB-001` según `1_PO_SPEC.md` y `2B_IMPLEMENTATION_PLAN.md`, sin adelantar servicios ni pantallas de iniciativas futuras).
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
{"summary": "# MEGA-028-WEB-001 Plan de Implementación de Arquitectura\n## 1. Diagrama de Secuencia (Mermaid.js)\nsequenceDiagram\nparticipant Usuario as Usuario (Navegador)", "sections": [{"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "API_CONTRACTS", "chunk_indices": [1], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [6], "es_contrato_exacto": true}, {"seccion": "4. Archivos a Crear o Modificar en sandboxes/MEGA-028-WEB/", "chunk_count": 3, "section_key": "DATA_TESTIDS", "chunk_indices": [12, 19, 3], "es_contrato_exacto": true}, {"seccion": "3. Reglas de Negocio (Business Rules)", "chunk_count": 2, "section_key": "BUSINESS_RULES", "chunk_indices": [2, 3], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [4], "es_contrato_exacto": true}, {"seccion": "1. Sistema de Diseño, Paleta y Tokens (Light & Dark Mode — WCAG 2.1 AA)", "chunk_count": 1, "section_key": "DESIGN_TOKENS", "chunk_indices": [0], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "ARCH_PLAN": {"v": 1, "author": "HUMANO_MANUAL"}, "UXUI_SPEC": {"v": 1, "author": "HUMANO_MANUAL"}, "UI_PROTOTYPE": {"v": 1, "author": "HUMANO_MANUAL"}}, "issue_key": "MEGA-028-WEB-001", "updated_at": "2026-12-23T01:50:02.272421+00:00", "initiative_id": 102, "schema_version": "2.0.0", "completed_stages": ["ARCH", "PO", "UXUI"], "etapa_completada": "ARCH"}
```

### SECCIONES CONTRACTUALES EXACTAS
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** cliente autenticado del portal
**Quiero** acceder de forma segura a mi sesión, consultar mi listado de facturas filtrando por criterios específicos y descargar los comprobantes en PDF
**Para** gestionar eficientemente mi contabilidad y obtener los respaldos tributarios necesarios sin fricción.

#### [PO:ACCEPTANCE_CRITERIA]
## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)  
```gherkin
Feature: Gestión de Autenticación, Consulta de Facturas y Descarga de Comprobantes
  Como usuario del portal web
  Quiero autenticarme, listar mis facturas y descargar comprobantes PDF de forma segura
  Para operar el sistema cumpliendo con los estándares de calidad y seguridad

  Scenario: Inicio de sesión exitoso y navegación a facturas (Happy Path)
    Given que el usuario se encuentra en la "LoginPage"
    When ingresa credenciales válidas y hace clic en "Iniciar Sesión"
    Then el sistema almacena el token Bearer en el "AuthContext"
    And redirige al usuario a la ruta protegida "/invoices"
    And muestra el listado de facturas asociadas a su cuenta

  Scenario: Intento de acceso a ruta protegida sin autenticación (Edge Case)
    Given que el usuario no ha iniciado sesión
    When intenta acceder directamente a la URL "/invoices" a través de la barra de direcciones
    Then el componente "ProtectedRoute" intercepta la navegación
    And redirige inmediatamente al usuario hacia la "LoginPage"

  Scenario: Manejo de error en la descarga de un comprobante PDF (Edge Case)
    Given que el usuario está autenticado en la "InvoicesPage"
    And visualiza el listado de facturas
    When hace clic en el botón "Descargar PDF" de una factura y el servidor responde con un error 500
    Then el botón de descarga revierte su estado de carga a normal
    And el sistema muestra un mensaje de error claro indicando que la descarga falló

  Scenario: Accesibilidad y navegación por teclado en la pantalla de Login (Requisito No Funcional)
    Given que el usuario accede a la "LoginPage" utilizando un lector de pantalla o teclado
    When presiona la tecla "Tab" secuencialmente para navegar por los elementos interactivos
    Then el foco del teclado se desplaza de forma lógica y visible por los campos de usuario, contraseña y el botón de "Iniciar Sesión"
    And todos los campos de entrada cuentan con etiquetas ARIA asociadas correctamente
```

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
- **BR-01**: El cliente API (`frontend/src/services/api.ts`) debe inyectar automáticamente el token de autenticación en formato Bearer en todas las cabeceras HTTP de solicitudes protegidas, basándose en los esquemas tipados de `auth_openapi.json` e `invoices_openapi.json`.
- **BR-02**: El acceso a rutas privadas (`frontend/src/components/ProtectedRoute.tsx`) está condicionado estrictamente a la validez de la sesión en el `AuthContext`. Si el token expira o no existe, el usuario debe ser redirigido automáticamente a la `LoginPage`.

- **BR-03**: La pantalla de consulta de facturas (`frontend/src/pages/InvoicesPage.tsx`) debe permitir filtrar los resultados simultáneamente por rango de fechas (desde/hasta) y estado de la factura, validando que la fecha "desde" no sea posterior a la fecha "hasta".
- **BR-04**: El botón de descarga de comprobante PDF debe bloquearse visualmente y mostrar un indicador de carga (spinner) durante el proceso de obtención del archivo, manejando errores de red mediante una notificación emergente sin bloquear la interfaz general.
- **BR-05**: Se prohíbe explícitamente desarrollar componentes o vistas relacionadas con el panel de soporte, así como alterar las estructuras de datos definidas en los contratos OpenAPI del backend.

#### [UXUI:DATA_TESTIDS]
## 4. Tabla Obligatoria de Selectores `data-testid`  
| Selector `data-testid` | Elemento / Pantalla | Contrato / Flujo Gherkin Asociado |
| --- | --- | --- |
| `login-page` | Contenedor principal de `LoginPage` | Escenario Login / ProtectedRoute / Accesibilidad |
| `login-form` | Formulario de autenticación | `POST /api/auth/login` (`LoginRequest`) |
| `login-email-input` | Input de correo electrónico | `LoginRequest.email` + navegación `Tab` |
| `login-password-input` | Input de contraseña | `LoginRequest.password` + navegación `Tab` |
| `login-submit-btn` | Botón "Iniciar Sesión" | Submit login + estado Loading |
| `login-error-alert` | Alerta inline de error de login | `401 ErrorResponse` |
| `protected-redirect-notice` | Aviso al redirigir desde ruta privada sin sesión | Escenario `ProtectedRoute` (`/invoices` -> `/login`) |
| `portal-header` | Barra superior del portal autenticado | Navegación base (sin panel de soporte — BR-05) |
| `user-profile-badge` | Nombre, correo y rol del titular | `GET /api/auth/me` (`UserResponse`) |
| `theme-toggle-btn` | Interruptor Light/Dark Mode | Soporte Dark Mode |
| `logout-btn` | Botón "Cerrar Sesión" | Limpieza de `AuthContext` y redirección a `/login` |
| `invoices-page` | Contenedor principal de `InvoicesPage` | Ruta protegida `/invoices` |
| `filter-start-date` | Input fecha "Desde" (`start_date`) | BR-03 filtro rango de fechas |
| `filter-end-date` | Input fecha "Hasta" (`end_date`) | BR-03 filtro rango de fechas |
| `filter-status-select` | Selector de estado (`InvoiceStatus`) | BR-03 (`PAID`, `PENDING`, `OVERDUE`, `CANCELLED`) |
| `filter-apply-btn` | Botón "Aplicar filtros" | Ejecuta `GET /api/invoices` |
| `filter-reset-btn` | Botón "Limpiar" | Restablece filtros y página `1` |
| `filter-date-error` | Mensaje de error cuando `start_date > end_date` | Validación BR-03 |
| `invoices-loading-state` | Skeleton de carga de tabla | Estado Loading |
| `invoices-empty-state` | Estado vacío cuando `items.length === 0` | Estado Empty |
| `invoices-table` | Tabla de facturas del titular | `PaginatedInvoiceResponse.items` |
| `invoice-row-{id}` | Fila de factura individual | `InvoiceSummary.id` |
| `invoice-status-{id}` | Badge de estado de la factura | `InvoiceSummary.status` |
| `invoice-detail-btn-{id}` | Botón "Ver detalle" | `GET /api/invoices/{id}` (`InvoiceDetail`) |
| `invoice-download-btn-{id}` | Botón "Descargar PDF" por fila | `GET /api/invoices/{id}/receipt` (BR-04) |
| `invoice-download-spinner-{id}` | Indicador de carga dentro del botón PDF | Bloqueo visual durante descarga (BR-04) |
| `pagination-info` | Resumen de página y total de registros | `PaginationMeta` |
| `pagination-prev-btn` | Botón página anterior | `page - 1` |
| `pagination-next-btn` | Botón página siguiente | `page + 1` |
| `invoice-detail-modal` | Modal de detalle de factura | `InvoiceDetail` (`items`, `net_amount`, `tax_amount`) |
| `invoice-detail-items` | Tabla de líneas de detalle dentro del modal | `InvoiceLineItem[]` |
| `invoice-detail-download-btn` | Botón "Descargar PDF" dentro del modal | Descarga desde detalle |
| `invoice-detail-close-btn` | Botón cerrar modal | Accesibilidad / cierre |
| `toast-container` | Contenedor `aria-live="polite"` de toasts | Notificaciones no bloqueantes |
| `toast-error` | Toast de error (ej. HTTP 500 en descarga PDF) | Escenario Error 500 en descarga PDF |
| `toast-success` | Toast de confirmación de descarga PDF | Estado Success |

#### [UXUI:DESIGN_TOKENS]
# MEGA-028-WEB-001 Especificación UX/UI y Contratos de Interfaz  
## 1. Sistema de Diseño, Paleta y Tokens (Light & Dark Mode — WCAG 2.1 AA)  
| Token CSS | Light Mode | Dark Mode | Uso Principal | Contraste AA |
| --- | --- | --- | --- | --- |
| `--bg-canvas` | `#F8FAFC` | `#0F172A` | Fondo general del portal | Base |
| `--bg-surface` | `#FFFFFF` | `#1E293B` | Tarjetas, tabla de facturas y modal de detalle | Base |
| `--border-subtle` | `#CBD5E1` | `#334155` | Bordes de inputs, filas y divisores | >= 3:1 UI |
| `--text-primary` | `#0F172A` | `#F8FAFC` | Títulos, montos, etiquetas de formulario | >= 14:1 |
| `--text-secondary` | `#475569` | `#CBD5E1` | Fechas, subtítulos, metadatos de paginación | >= 7:1 |
| `--brand-primary` | `#1D4ED8` | `#3B82F6` | Botón primario, foco activo, enlaces | >= 4.5:1 (blanco) |
| `--brand-hover` | `#1E40AF` | `#2563EB` | Hover de acciones primarias | >= 6:1 |
| `--status-paid` | `#065F46` / `#D1FAE5` | `#6EE7B7` / `#064E3B` | Badge `PAID` | >= 7:1 |
| `--status-pending` | `#92400E` / `#FEF3C7` | `#FCD34D` / `#78350F` | Badge `PENDING` | >= 7:1 |
| `--status-overdue` | `#991B1B` / `#FEE2E2` | `#FCA5A5` / `#7F1D1D` | Badge `OVERDUE` y alertas de error | >= 7:1 |
| `--status-cancelled` | `#334155` / `#E2E8F0` | `#CBD5E1` / `#334155` | Badge `CANCELLED` | >= 7:1 |
  
**Tipografía y Ritmo:** `Inter, system-ui, sans-serif`; montos y folios en `tabular-nums`; escala base `14px` (tablas/labels) y `20px–24px` (encabezados). Espaciado en múltiplos de `4px` (`p-4`, `p-6`, `gap-4`).

#### [ARCH:API_CONTRACTS]
## 2. Contratos de Datos y Esquema de Estado  
### 2.1 Tipos TypeScript Derivados de Contratos OpenAPI (`frontend/src/types/contracts.ts`)  
Todos los tipos corresponden uno a uno con `auth_openapi.json` e `invoices_openapi.json` (sin inventar campos ni alterar estructuras del backend — BR-05):  
```ts
// === Derivados de auth_openapi.json ===
export type UserRole = 'cliente' | 'soporte';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: 'bearer';
  expires_in: number;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface ValidationErrorItem {
  loc: Array<string | number>;
  msg: string;
  type: string;
}

export interface HTTPValidationError {
  detail: ValidationErrorItem[];
}

// === Derivados de invoices_openapi.json ===
export type InvoiceStatus = 'PAID' | 'PENDING' | 'OVERDUE' | 'CANCELLED';

export interface InvoiceLineItem {
  description: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
}

export interface InvoiceSummary {
  id: string;
  invoice_number: string;
  owner_id: string;
  issue_date: string; // YYYY-MM-DD
  due_date: string;   // YYYY-MM-DD
  status: InvoiceStatus;
  currency: string;
  total_amount: string;
}

export interface InvoiceDetail extends InvoiceSummary {
  tax_amount: string;
  net_amount: string;
  payment_method: string | null;
  paid_at: string | null;
  items: InvoiceLineItem[];
}

export interface PaginationMeta {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedInvoiceResponse {
  items: InvoiceSummary[];
  pagination: PaginationMeta;
}

export interface InvoiceListQuery {
  page?: number;
  limit?: number;
  status?: InvoiceStatus | '';
  start_date?: string;
  end_date?: string;
}

// Error unificado compatible con auth_openapi.json e invoices_openapi.json
export interface ErrorResponse {
  detail: string;
  code: string;
  status_code?: number;
}

export interface ReceiptDownloadResult {
  blob: Blob;
  filename: string;
}

```

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Inicio de sesión exitoso y navegación a facturas (Happy Path) | `login-page`, `login-form`, `login-email-input`, `login-password-input`, `login-submit-btn`, `portal-header`, `user-profile-badge`, `invoices-page`, `invoices-table`, `invoice-row-{id}` | Usuario ingresa credenciales válidas y envía `login-form` (`handleSubmit` -> `AuthContext.login` -> `api.postLogin` + `api.getCurrentUser`) | `AuthContext` guarda `access_token` y perfil; navega a `/invoices`; `InvoicesPage` ejecuta `api.getInvoices({ page: 1, limit: 10 })` con header `Authorization: Bearer ...` y renderiza el listado |
| Intento de acceso a ruta protegida sin autenticación (Edge Case) | `protected-redirect-notice`, `login-page`, `login-form` | Usuario sin sesión navega directamente a `/invoices` (`ProtectedRoute` evalúa `isAuthenticated === false`) | `ProtectedRoute` intercepta y retorna `<Navigate '/invoices' redirectedFrom: replace state="{{" to="/login" }}/>`; `LoginPage` se renderiza y muestra `protected-redirect-notice` |
| Manejo de error en la descarga de un comprobante PDF (Edge Case) | `invoices-page`, `invoice-download-btn-{id}`, `invoice-download-spinner-{id}`, `toast-container`, `toast-error` | Usuario hace clic en `invoice-download-btn-{id}` (`handleDownloadReceipt(id)` -> `api.downloadInvoiceReceipt(id)`) y el servidor responde HTTP `500` | Durante la petición el botón queda `disabled` mostrando `invoice-download-spinner-{id}`; al fallar `finally` limpia `downloadingIds`, el botón revierte a estado normal y se muestra `toast-error` con mensaje claro sin bloquear la UI |
| Accesibilidad y navegación por teclado en la pantalla de Login (Requisito No Funcional) | `login-page`, `login-email-input`, `login-password-input`, `login-submit-btn`, `login-error-alert` | Usuario navega secuencialmente con tecla `Tab` en `LoginPage` y lectores de pantalla inspeccionan atributos ARIA | El foco avanza en orden lógico y visible (`login-email-input` -> `login-password-input` -> `login-submit-btn`); todos los inputs tienen `<label htmlFor>`, `aria-required="true"`, `aria-invalid` y `aria-describedby` vinculados |
| Filtrado simultáneo por fechas y estado + detalle de factura (BR-03, BR-04) | `filter-start-date`, `filter-end-date`, `filter-status-select`, `filter-apply-btn`, `filter-reset-btn`, `filter-date-error`, `invoices-loading-state`, `invoices-empty-state`, `invoice-detail-btn-{id}`, `invoice-detail-modal`, `invoice-detail-items`, `invoice-detail-download-btn`, `invoice-detail-close-btn`, `pagination-info`, `pagination-prev-btn`, `pagination-next-btn`, `toast-success` | Usuario aplica filtros (`handleApplyFilters`) o consulta detalle (`handleOpenDetail(id)`) | Si `start_date > end_date` muestra `filter-date-error` sin llamar API; si es válido consulta `GET /api/invoices` con todos los filtros y página `1`; al abrir detalle invoca `GET /api/invoices/{id}` y muestra modal accesible con `items`, neto, impuesto, total y botón de descarga PDF |

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* **`frontend/src/services/api.ts`** *(Crear)*: Cliente HTTP tipado basado en `fetch` con inyección automática de `Authorization: Bearer`, refresh transparente ante `401`, clase `ApiError` y descarga binaria de PDF con lectura de `Content-Disposition`.
* **`frontend/src/context/AuthContext.tsx`** *(Crear)*: Proveedor React de autenticación (`AuthProvider` y hook `useAuth`), persistencia en `sessionStorage`, verificación de expiración, conexión con `api.ts` y soporte de `logout`.
* **`frontend/src/components/ProtectedRoute.tsx`** *(Crear)*: Componente guard de rutas privadas que verifica sesión válida en `AuthContext`, renderiza estado de verificación inicial mientras hidrata y redirige a `/login` preservando `redirectedFrom`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* Ejecutar `npm install` dentro de `sandboxes/MEGA-028-WEB/frontend/` y verificar disponibilidad de `tsc`, `vite` y `vitest`.  
3. **Crear los tipos estrictos desde OpenAPI (`frontend/src/types/contracts.ts`):**
* Declarar exactamente las interfaces y uniones de la Sección 2.1 (`UserRole`, `LoginRequest`, `RefreshTokenRequest`, `TokenResponse`, `UserResponse`, `InvoiceStatus`, `InvoiceLineItem`, `InvoiceSummary`, `InvoiceDetail`, `PaginationMeta`, `PaginatedInvoiceResponse`, `InvoiceListQuery`, `ErrorResponse`, `HTTPValidationError`, `ReceiptDownloadResult`).  
4. **Implementar el cliente API con inyección Bearer (`frontend/src/services/api.ts`):**
* Implementar la clase `ApiError`, el registro de callbacks `configureAuthHandlers` y la función base `requestJson<T>(path, options)` que:
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
5. **Implementar `frontend/src/context/AuthContext.tsx`:**
* Gestionar estado `{ accessToken, refreshToken, expiresAt, user, isInitializing }`, sincronizando tokens en `sessionStorage`.
* Registrar los callbacks en `configureAuthHandlers` al montar el proveedor.
* En la inicialización (`useEffect`), si existe sesión guardada y no ha expirado, llamar a `getCurrentUser()`; si falla o venció, ejecutar `logout('expired')`.
* Exponer `login`, `logout`, `user`, `accessToken`, `isAuthenticated` e `isInitializing` mediante `useAuth()`.  
6. **Implementar `frontend/src/components/ProtectedRoute.tsx`:**
* Consumir `useAuth()`.
* Mientras `isInitializing` sea `true`, mostrar un contenedor accesible con `role="status"` ("Verificando sesión...").
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
### 2.3 Arquitectura del Cliente API (`frontend/src/services/api.ts`)  
| Capacidad | Especificación Técnica |
| --- | --- |
| **Configuración Base** | `API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''` (compatible con rutas relativas `/` definidas en `servers` de `auth_openapi.json` y proxy de Vite en desarrollo). |
| **Inyección Bearer Automática (BR-01)** | `api.ts` expone `configureAuthHandlers({ getAccessToken, getRefreshToken, onTokensRefreshed, onUnauthorized })`. Toda llamada marcada con `requiresAuth: true` adjunta `Authorization: Bearer ${token}` automáticamente. |
| **Renovación Transparente y Manejo `401`** | Si una petición protegida recibe `401` y existe `refreshToken`, ejecuta una sola promesa compartida (`refreshInFlight`) contra `POST /api/auth/refresh`. Si logra renovar, reintenta la petición original una vez; si falla o no hay refresh token, invoca `onUnauthorized()` para cerrar sesión y redirigir a `/login`. |
| **Clase `ApiError`** | Extiende `Error` con `{ status: number; code: string; detail: string; raw?: unknown }`. Parsea tanto `ErrorResponse` como `HTTPValidationError` y fallos de red/500 con mensajes claros en español. |
| **Descarga Binaria PDF (`downloadInvoiceReceipt`)** | Realiza `GET /api/invoices/${encodeURIComponent(id)}/receipt` con `Accept: application/pdf` y `Authorization: Bearer ...`. Valida `response.ok` (si recibe `500`, `403`, `404` o error de red lanza `ApiError`), extrae el nombre desde `Content-Disposition` con fallback `factura_${id}.pdf` y retorna `{ blob, filename }`. |
| **Endpoints Soportados (Estrictos)** | `postLogin`, `postRefreshToken`, `getCurrentUser`, `getInvoices`, `getInvoiceDetail`, `downloadInvoiceReceipt`. Prohibido añadir endpoints de soporte (BR-05). |
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* Inyecte `Authorization: Bearer ${token}` cuando `requiresAuth` sea `true`.
* Ante HTTP `401` en rutas protegidas, intente una única renovación vía `POST /api/auth/refresh` (con deduplicación `refreshInFlight`); si falla, dispare `onUnauthorized()`.
* Parsee errores `ErrorResponse` y `HTTPValidationError` en instancias `ApiError`.  
* Implementar `postLogin`, `postRefreshToken`, `getCurrentUser`, `getInvoices` (construyendo `URLSearchParams` solo con parámetros presentes), `getInvoiceDetail` y `downloadInvoiceReceipt` (retornando `{ blob, filename }` y extrayendo `filename` de `Content-Disposition` con fallback `factura_${id}.pdf`).  
5. **Implementar `frontend/src/context/AuthContext.tsx`:**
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

---

## FASE FINAL DE DESARROLLO: HANDOFF OBLIGATORIO A QA (PROHIBIDO CERRAR INICIATIVA)

**IMPORTANTE:** NO ejecutes ningún script que marque la iniciativa como `COMPLETED` ni corras el antiguo `qa_agent.py` automático. Tu trabajo en esta etapa de Desarrollo termina dejando preparado el entorno y el prompt dinámico para la etapa de **QA en Antigravity**.

Cuando hayas terminado de implementar y compilar el código en `./`, ejecuta obligatoriamente estos 2 pasos finales:

### PASO 1: Generar el archivo `.agentscontext/MEGA-028-WEB-001/4_QA_TASK.md`
Basándote en el código real que acabas de escribir (nombres exactos de archivos, rutas, endpoints, selectores DOM/HTML o direcciones de memoria/subrutinas ASM) y cruzándolo con los contratos disponibles:
- `.agentscontext/MEGA-028-WEB-001/1_PO_SPEC.md`
- `.agentscontext/MEGA-028-WEB-001/2A_UXUI_SPEC.md` y `.agentscontext/MEGA-028-WEB-001/UI_PROTOTYPE.html`
- `.agentscontext/MEGA-028-WEB-001/2B_IMPLEMENTATION_PLAN.md`
- `./PROJECT_CONTEXT.md`

Crea el archivo `.agentscontext/MEGA-028-WEB-001/4_QA_TASK.md` con la siguiente estructura exacta (rellenando las secciones entre corchetes con los datos reales de tu implementación):

```markdown
# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-WEB-001
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `.agentscontext/MEGA-028-WEB-001`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, diseñar y escribir las pruebas automatizadas en la tecnología correspondiente al proyecto, ejecutarlas en la terminal y registrar el veredicto certificando el Definition of Done (DoD).

## 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
[LISTAR AQUÍ LOS ARCHIVOS CREADOS/MODIFICADOS EN `./`, SUS FUNCIONES, ENDPOINTS, SELECTORES UI O SUBRUTINAS PRINCIPALES Y CÓMO SE COMPILA/EJECUTA LA APLICACIÓN]

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` y los contratos en `.agentscontext/MEGA-028-WEB-001/`. Debes escribir y ejecutar en `./` una suite de pruebas automatizadas en la tecnología nativa del proyecto que valide:

1. **Pruebas Funcionales de Casos de Uso:**
   [DETALLAR AQUÍ CADA CRITERIO DE ACEPTACIÓN Y QUÉ FUNCIÓN/RUTA/INTERACCIÓN REAL DEL CÓDIGO DEBE PROBAR EL TEST]

2. **Pruebas de Paridad Visual y Diseño:**
   [DETALLAR AQUÍ QUÉ COMPONENTES O LAYOUT DEBEN VERIFICARSE, O INDICAR 'N/A' SI UX/UI FUE OMITIDO]

3. **Pruebas de Arquitectura y Anti-Stubs:**
   [DETALLAR AQUÍ CONTRATOS, MANEJO DE ERRORES Y AUSENCIA DE STUBS, O INDICAR 'N/A' SI ARCH FUE OMITIDO]

4. **Pruebas de Conformidad de Contratos Upstream (Shift-Left Contract Conformance):**
   - Validar conformidad estricta contra `services/MEGA-028-WEB-001/contracts/auth_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).
   - Validar conformidad estricta contra `services/MEGA-028-WEB-001/contracts/invoices_openapi.json` (`OPENAPI_3_1` v1.0.0): verificar que rutas, payloads, códigos HTTP y tipos de datos coincidan al 100% (Shift-Left Contract Conformance).

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Escribe el archivo de pruebas** dentro de `./tests/` (o la ruta de tests del proyecto).
2. **Ejecuta las pruebas en la terminal del IDE** y captura la salida real (`stdout`, `stderr` y `exit_code`).
3. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados en `./`.
4. **Genera el archivo `.agentscontext/MEGA-028-WEB-001/4_QA_REPORT.json`** respetando estrictamente el esquema JSON oficial y un resumen legible en `.agentscontext/MEGA-028-WEB-001/QA_REPORT.txt`.
   - **Regla de Oro:** Si al menos 1 test falla o si cualquier DoD activo incumple un requisito, `overall_status` DEBE ser `"REJECTED"`.
5. **Cierre y envío del reporte QA:** Si creaste o ajustaste pruebas productivas, haz `git add <tests> && git commit -m "test(MEGA-028-WEB-001): suite de verificación QA" && git push origin main` (nunca agregues `.agentscontext/` ni `.DS_Store`). Tras generar `.agentscontext/MEGA-028-WEB-001/4_QA_REPORT.json`, ejecuta:
   ```bash
   python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-WEB-001
   ```
   (o registra el resultado en la pestaña QA de la plataforma web). Al aprobarse (`PASSED`), la iniciativa se promoverá a `08_PR_REVIEW` con Pull Request si el proyecto tiene repositorio Git.
```

### PASO 2: Notificar Entrega de Desarrollo (Modo Híbrido / Laboratorio)
Puedes utilizar cualquiera de las siguientes vías habilitadas:

- **Opción CLI Bridge (`BRIDGE_CLI`):**
  Asegura `.agentscontext/MEGA-028-WEB-001/3_DEV_OUTPUT.md` con el resumen técnico real de archivos y pruebas, y ejecuta en tu terminal:
  ```bash
  python3 .agentscontext/ma_bridge.py complete-dev --issue MEGA-028-WEB-001 --push
  ```

- **Opción Rama Git (`GIT_BRANCH`):**
  Asegura `.agentscontext/MEGA-028-WEB-001/3_DEV_OUTPUT.md` (excluye `.agentscontext/`, `.antigravity/`, `PROJECT_CONTEXT.md` y `.DS_Store` del commit; **PROHIBIDO** hacer `git push` directo a `main`) y ejecuta:
  ```bash
  git checkout -b main 2>/dev/null || git checkout main
  git add <archivos_de_codigo>
  git commit -m "feat(MEGA-028-WEB-001): complete dev task"
  git push -u origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma web para certificar)*

- **Opción Manual (`MANUAL_ZIP`):**
  Copia o sube el contenido de `.agentscontext/MEGA-028-WEB-001/3_DEV_OUTPUT.md` en la pestaña de Desarrollo de la plataforma web.

*(Retrocompatibilidad terminal local: `python orchestrator.py --handoff-qa MEGA-028-WEB-001`)*