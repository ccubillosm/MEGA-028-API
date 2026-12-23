# TAREA DE AUDITORÍA QA Y AUTOMATIZACIÓN DE PRUEBAS (ANTIGRAVITY QA STAGE)
**Iniciativa:** MEGA-028-API-001
**Espacio de Trabajo (Repositorio):** `./`
**Directorio de Contexto:** `./.agentscontext/MEGA-028-API-001`

## 1. MISIÓN DEL AGENTE QA EN ANTIGRAVITY
Actúa como **Principal SDET y Auditor de Código (Estilo CodeRabbit)**. El desarrollo ha finalizado. Tu objetivo NO es hacer un smoke test superficial, sino auditar el código fuente real línea por línea, ejecutar verificaciones automatizadas reales en la terminal/navegador y registrar un veredicto objetivo en `.agentscontext/MEGA-028-API-001/4_QA_REPORT.json`.

## 1B. REQUERIMIENTO ORIGINAL DE LA INICIATIVA (FUENTE DE VERDAD)
Objetivo: Implementar servicio backend de autenticación JWT con roles (cliente, soporte) y publicar el contrato auth_openapi.json.
Archivos: backend/auth/router.py, backend/auth/service.py, backend/auth/schemas.py, backend/tests/test_auth.py, contracts/auth_openapi.json.
Criterios:
- Exponer POST /api/auth/login, POST /api/auth/refresh y GET /api/auth/me con Bearer JWT.
- Hashear contraseñas y validar roles cliente y soporte en rutas protegidas.
- Exportar auth_openapi.json con esquemas de sesión, usuario y errores HTTP.
- Cubrir login válido, rechazo 401 y permisos 403 con Pytest.
No hacer: No incluir lógica de facturas, comprobantes ni tickets de soporte.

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
- `backend/__init__.py` (1 bytes)
- `backend/auth/__init__.py` (322 bytes)
- `backend/auth/router.py` (3438 bytes) -> Funciones: get_current_user, require_roles, _role_guard, login_endpoint, refresh_endpoint
- `backend/auth/schemas.py` (1475 bytes)
- `backend/auth/service.py` (6183 bytes) -> Funciones: __init__, hash_password, verify_password, __init__, _seed_default_users
- `backend/tests/__init__.py` (1 bytes)
- `backend/tests/test_auth.py` (5640 bytes) -> Funciones: _login, test_login_and_get_me_cliente_happy_path, test_login_soporte_and_access_support_only, test_repository_uses_bcrypt_hashing, test_login_invalid_credentials_returns_401
- `contracts/.contracts_manifest.json` (441 bytes)
- `contracts/auth_openapi.json` (9754 bytes)
- `main.py` (39 bytes)
- `pytest.ini` (122 bytes)
- `services/MEGA-028-API-002/contracts/.contracts_manifest.json` (441 bytes)
- `services/MEGA-028-API-002/contracts/auth_openapi.json` (11563 bytes)
- `services/MEGA-028-API-003/contracts/.contracts_manifest.json` (441 bytes)
- `services/MEGA-028-API-003/contracts/auth_openapi.json` (11563 bytes)
- `tests/conftest.py` (85 bytes)
- `tests/test_smoke.py` (545 bytes) -> Funciones: test_app_boot_and_openapi_smoke

## 2B. DETALLE TÉCNICO REPORTADO POR DEV (SOLO REFERENCIA — NO REEMPLAZA LAS DIRECTIVAS DEL PERFIL)
### 2. INVENTARIO REAL DE LO IMPLEMENTADO EN DESARROLLO
- `backend/__init__.py`: paquete raíz `backend`.
- `backend/auth/__init__.py`: exporta `auth_router`, `get_current_user`, `require_roles`, `AuthHTTPException`, `AuthService`, `UserRepository`, `auth_service`.
- `backend/auth/schemas.py`: modelos Pydantic v2 (`UserRole`, `LoginRequest`, `RefreshRequest`, `TokenResponse`, `UserProfile`, `SupportAccessResponse`, `ErrorResponse`, `TokenPayload`, `UserInDB`).
- `backend/auth/service.py`: hashing `bcrypt` (`hash_password`, `verify_password`), `AuthHTTPException`, `UserRepository` con usuarios semilla (`cliente_test@example.com` y `soporte_test@example.com`), y `AuthService` con JWT `HS256` (`os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")` por convención obligatoria multi-nodo, claim `sub`, `token_type` `access`/`refresh`, expiración 15m/7d).
- `backend/auth/router.py`: `APIRouter(prefix="/api/auth", tags=["Auth"])`, `HTTPBearer(auto_error=False, scheme_name="BearerAuth")`, dependencias `get_current_user` y `require_roles`, y endpoints:
  - `POST /api/auth/login` (`login_endpoint`)
  - `POST /api/auth/refresh` (`refresh_endpoint`)
  - `GET /api/auth/me` (`get_me_endpoint`)
  - `GET /api/auth/support-only` (`support_only_endpoint`)
- `main.py`: integra `auth_router`, exception handlers para `AuthHTTPException` y `RequestValidationError` retornando `ErrorResponse`, endpoints `/` y `/health`, y función `export_auth_openapi()`.
- `contracts/auth_openapi.json`: regenerado directamente desde `export_auth_openapi()` en `main.py` (OpenAPI `3.1.0`, título `MEGA-028 API - Backend Service API`, coincidencia exacta con `app.openapi()`).
- `pytest.ini`: `testpaths = tests backend/tests`, `pythonpath = .`.
- `tests/conftest.py` y `tests/test_smoke.py`: smoke test de arranque y `/openapi.json` / `/health`.
- `backend/tests/__init__.py` y `backend/tests/test_auth.py`: 12 pruebas unitarias y de integración con `TestClient`.

**Ejecución de pruebas:**
```bash
.venv/bin/pytest -v
```
(Entorno virtual local `.venv` Python 3.12 con `fastapi`, `pydantic`, `email-validator`, `pyjwt`, `bcrypt==4.3.0`, `httpx`, `pytest`. Última corrida: **13 passed, 0 failed**, `exit_code: 0`.)

## 3. PLAN DE PRUEBAS A IMPLEMENTAR Y EJECUTAR (SEGÚN STACK DEL PROYECTO)
Lee `./PROJECT_CONTEXT.md` (si existe) y los artefactos en `./.agentscontext/MEGA-028-API-001/`. Ejecuta verificaciones reales en la tecnología adecuada (Pytest / pruebas automatizadas de API, contratos y precisión en terminal) cubriendo:

1. **Pruebas Funcionales de Casos de Uso (`1_PO_SPEC.md` / Requerimiento Original):**
## 4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)  
```gherkin
Feature: Autenticación JWT y Control de Acceso Base
  Como sistema backend
  Quiero gestionar el ciclo de vida de la sesión del usuario mediante JWT
  Para garantizar acceso seguro y basado en roles a los endpoints

  Scenario: Autenticación exitosa y obtención de perfil (Happy Path)
    Given que el usuario "cliente_test@example.com" existe con contraseña "Password123!" y rol "cliente"
    When envíos una petición POST a "/api/auth/login" con las credenciales correctas
    Then el código de respuesta HTTP debe ser 200
    And la respuesta debe contener un "access_token" y un "refresh_token"
    When realizo una petición GET a "/api/auth/me" incluyendo el "access_token" como Bearer Token
    Then el código de respuesta HTTP debe ser 200
    And la respuesta debe incluir el correo "cliente_test@example.com" y el rol "cliente"

  Scenario: Rechazo de autenticación por credenciales inválidas (Edge Case)
    Given que el usuario "cliente_test@example.com" existe en el sistema
    When envíos una petición POST a "/api/auth/login" con el correo correcto y la contraseña "PasswordErronea!"
    Then el código de respuesta HTTP debe ser 401
    And la respuesta debe contener un esquema de error HTTP con el mensaje "Credenciales inválidas"

  Scenario: Denegación de acceso por falta de permisos de rol (Edge Case)
    Given que un usuario con rol "cliente" se ha autenticado exitosamente
    When intenta acceder a un recurso protegido exclusivo para el rol "soporte"
    Then el código de respuesta HTTP debe ser 403
    And la respuesta debe indicar que no cuenta con los permisos necesarios para realizar la acción

  Scenario: Accesibilidad y cumplimiento del contrato OpenAPI (Requisito No Funcional)
    Given que el servicio backend ha sido desplegado
    When se genera o consulta el archivo en la ruta "contracts/auth_openapi.json"
    Then el archivo debe existir y cumplir con la especificación OpenAPI 3.x
    And debe documentar correctamente los esquemas para sesión, usuario y los códigos de error HTTP (401, 403, 422, 200) asegurando legibilidad y contraste en herramientas de documentación automatizadas
```

2. **Pruebas de Paridad Visual y Diseño (`2A_UXUI_SPEC.md` y `UI_PROTOTYPE.html` / Directivas del Perfil):**
(Consultar selectores data-testid en contexto RAG)

3. **Pruebas de Arquitectura, Fronteras y Anti-Stubs (`2B_IMPLEMENTATION_PLAN.md` / Directivas del Perfil):**
### 2.3 Endpoints Expuestos  
| Método | Ruta | Autenticación / Rol | Respuestas Documentadas |
| --- | --- | --- | --- |
| `POST` | `/api/auth/login` | Pública | `200` (`TokenResponse`), `401` (`ErrorResponse`), `422` (`ErrorResponse`) |
| `POST` | `/api/auth/refresh` | Pública (requiere `refresh_token` válido en body) | `200` (`TokenResponse`), `401` (`ErrorResponse`), `422` (`ErrorResponse`) |
| `GET` | `/api/auth/me` | `BearerAuth` (`cliente` o `soporte`) | `200` (`UserProfile`), `401` (`ErrorResponse`) |
| `GET` | `/api/auth/support-only` | `BearerAuth` + rol exclusivo `soporte` | `200` (`SupportAccessResponse`), `401` (`ErrorResponse`), `403` (`ErrorResponse`) |

## 3B. HANDOFF Y CONTEXTO RAG ENSAMBLADO (`handoff.json` + BÓVEDA)
### HANDOFF ESTRUCTURADO DE PIPELINE (`handoff.json`)
```json
{"summary": "# Entrega de Desarrollo — MEGA-028-API-001 (Iteración de Remediación QA)\n## Resumen Técnico\nSe resolvieron los hallazgos de la auditoría QA (`4_QA_REPORT.json`) manteniendo intactos los contratos de código y la convención JWT obligatoria del proyecto:", "sections": [{"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "DATA_MODELS", "chunk_indices": [1], "es_contrato_exacto": true}, {"seccion": "2. Contratos de Datos y Esquema de Estado", "chunk_count": 1, "section_key": "API_CONTRACTS", "chunk_indices": [3], "es_contrato_exacto": true}, {"seccion": "3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)", "chunk_count": 1, "section_key": "TRACEABILITY_MATRIX", "chunk_indices": [4], "es_contrato_exacto": true}, {"seccion": "3. Reglas de Negocio (Business Rules)", "chunk_count": 2, "section_key": "BUSINESS_RULES", "chunk_indices": [3, 4], "es_contrato_exacto": true}, {"seccion": "4. Criterios de Aceptación (Sintaxis Gherkin Obligatoria)", "chunk_count": 1, "section_key": "ACCEPTANCE_CRITERIA", "chunk_indices": [5], "es_contrato_exacto": true}], "artifacts": {"PO_SPEC": {"v": 1, "author": "AGENTE_PO"}, "QA_TASK": {"v": 1, "author": "DEV_BRIDGE"}, "DEV_TASK": {"v": 2, "author": "QA_AGENT"}, "ARCH_PLAN": {"v": 3, "author": "AGENTE_ARQUITECTO"}, "QA_REPORT": {"v": 1, "author": "AGENTE_QA"}, "DEV_OUTPUT": {"v": 2, "author": "AGENTE_DESARROLLADOR"}}, "issue_key": "MEGA-028-API-001", "updated_at": "2026-12-22T23:36:24.142219+00:00", "initiative_id": 99, "schema_version": "2.0.0", "completed_stages": ["ARCH", "DEV", "PO", "QA"], "etapa_completada": "DEV"}
```

### SECCIONES CONTRACTUALES ADICIONALES
#### [PO:USER_STORY]
## 2. Historia de Usuario (Formato INVEST)
**Como** usuario del sistema (cliente o personal de soporte)
**Quiero** autenticarme de forma segura mediante credenciales para obtener un token JWT
**Para** acceder a los recursos protegidos de la API según los permisos de mi rol asignado

#### [PO:BUSINESS_RULES]
## 3. Reglas de Negocio (Business Rules)
- **BR-01:** Las contraseñas de los usuarios deben almacenarse utilizando un algoritmo de hashing seguro (ej. bcrypt). Las contraseñas en texto plano nunca deben persistirse ni devolverse en las respuestas de la API.
- **BR-02:** El endpoint `POST /api/auth/login` debe validar las credenciales contra la base de datos y, en caso de éxito, retornar un Access Token (JWT) con expiración corta y un Refresh Token.
- **BR-03:** El endpoint `GET /api/auth/me` requiere obligatoriamente un token JWT válido en la cabecera de autorización (`Authorization: Bearer <token>`) y debe retornar el perfil del usuario autenticado incluyendo su rol.

- **BR-04:** Las rutas protegidas deben validar el rol del usuario extraído del JWT; si el usuario no posee el rol autorizado, el sistema debe denegar el acceso retornando un código HTTP 403.
- **BR-05:** El contrato OpenAPI debe estar disponible y actualizado en `contracts/auth_openapi.json`, reflejando estrictamente los esquemas de sesión, usuario y errores HTTP estándar.

#### [ARCH:TRACEABILITY_MATRIX]
## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)  
| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Autenticación exitosa y obtención de perfil (Happy Path) | N/A (Backend API — Rutas `POST /api/auth/login` y `GET /api/auth/me`, Handlers `login_endpoint` y `get_me_endpoint`) | Envío de `POST /api/auth/login` con `cliente_test@example.com` y `Password123!`, seguido de `GET /api/auth/me` con header `Authorization: Bearer {access_token}` | HTTP `200` en login con `access_token`, `refresh_token` y `token_type="bearer"`; HTTP `200` en `/me` retornando `email="cliente_test@example.com"` y `role="cliente"` sin exponer contraseña ni hash |
| Rechazo de autenticación por credenciales inválidas (Edge Case) | N/A (Backend API — Ruta `POST /api/auth/login`, Handler `login_endpoint` y `AuthService.authenticate_user`) | Envío de `POST /api/auth/login` con `cliente_test@example.com` y `PasswordErronea!` | HTTP `401` con payload `ErrorResponse`: `detail="Credenciales inválidas"`, `code="INVALID_CREDENTIALS"`, `status_code=401` |
| Denegación de acceso por falta de permisos de rol (Edge Case) | N/A (Backend API — Ruta `GET /api/auth/support-only`, Dependencia `require_roles(UserRole.SOPORTE)`) | Envío de `GET /api/auth/support-only` usando `access_token` de un usuario autenticado con rol `cliente` | HTTP `403` con payload `ErrorResponse`: `detail="No cuenta con los permisos necesarios para realizar la acción"`, `code="FORBIDDEN_ROLE"`, `status_code=403` |
| Accesibilidad y cumplimiento del contrato OpenAPI (Requisito No Funcional) | N/A (Backend API — Artefacto `contracts/auth_openapi.json`, Función `export_auth_openapi`) | Generación/lectura de `contracts/auth_openapi.json` y verificación contra `app.openapi()` | El archivo existe, es JSON válido OpenAPI `3.x`, declara `BearerAuth` y documenta los esquemas de sesión, usuario, error y códigos HTTP `200`, `401`, `403` y `422` |

### FRAGMENTOS SEMÁNTICOS RELEVANTES (MEMORIA RAG)
<untrusted_reference_doc source="memory:QA:GENERAL" sensitivity="INTERNAL">
},
"dod_audit": {
"po": {
"status": "FAILED",
"score": 75,
"items": [
{
"id": "PO-1",
"requirement": "POST /api/auth/login y GET /api/auth/me con Bearer JWT y rol cliente/soporte",
"status": "PASS",
"code_evidence": "backend/auth/router.py:52-91, backend/auth/service.py:142-176",
"gap": ""
},
{
"id": "PO-2",
"requirement": "Rechazo 401 con mensaje 'Credenciales inválidas' ante credenciales erróneas",
"status": "PASS",
"code_evidence": "backend/auth/service.py:148-153",
"gap": ""
},
{
"id": "PO-3",
"requirement": "Denegación 403 en ruta exclusiva de rol soporte para usuario cliente",
"status": "PASS",
"code_evidence": "backend/auth/router.py:39-49, 94-109",
"gap": ""
},
{
"id": "PO-4",
"requirement": "Contrato contracts/auth_openapi.json sincronizado con app.openapi()",
"status": "FAIL",
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:QA:GENERAL" sensitivity="INTERNAL">
"file": "backend/auth/service.py",
"line_start": 11,
"line_end": 11,
"category": "DATA_SECURITY",
"finding": "JWT_SECRET_KEY tiene un valor por defecto hardcodeado ('constellation-shared-jwt-secret-2026').",
"suggested_fix": "Exigir JWT_SECRET_KEY mediante variable de entorno en producción o fallar explícitamente si no está definida fuera de entornos de desarrollo/test."
}
],
"remediation_instructions": [
"Ejecutar export_auth_openapi() desde main.py para regenerar contracts/auth_openapi.json de modo que coincida exactamente con app.openapi().",
"Ejecutar pytest -v en un entorno Python con dependencias instaladas (fastapi, pydantic, email-validator, pyjwt, bcrypt, httpx, pytest) y confirmar 13/13 tests en verde antes de reenviar a QA."
],
"_metrics": {
"model_used": "Gemini Helium (Low)",
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
* Implementar la función `export_auth_openapi(output_path: Path = Path("contracts/auth_openapi.json"))` que invoque `app.openapi()`, cree el directorio `contracts/` si no existe y escriba el JSON formateado con `indent=2, ensure_ascii=False`.
* Ejecutar `export_auth_openapi()` para materializar `contracts/auth_openapi.json`.  
6. **Actualizar `pytest.ini` y construir la suite `backend/tests/test_auth.py`:**
* Ajustar `pytest.ini` agregando `pythonpath = .` y `testpaths = tests backend/tests`.
* Crear `backend/tests/__init__.py` y `backend/tests/test_auth.py` cubriendo:
* Login válido de `cliente` y `soporte` (`200`) y consulta posterior de `GET /api/auth/me` (`200`, verificando correo, rol y ausencia de `password`/`hashed_password`).
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:ARCH:GENERAL" sensitivity="INTERNAL">
## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-API/  
* **`backend/__init__.py`** *(Crear)*: Marca `backend` como paquete Python importable desde `main.py` y `pytest`.
* **`backend/auth/__init__.py`** *(Crear)*: Expone el router `auth_router`, dependencias `get_current_user` / `require_roles` y el servicio `auth_service`.
* **`backend/auth/schemas.py`** *(Crear)*: Define `UserRole`, `LoginRequest`, `RefreshRequest`, `TokenResponse`, `UserProfile`, `SupportAccessResponse`, `ErrorResponse`, `TokenPayload` y `UserInDB`.
* **`backend/auth/service.py`** *(Crear)*: Implementa hashing `bcrypt`, emisión/decodificación `PyJWT`, excepción tipada `AuthHTTPException`, `UserRepository` con usuarios semilla y `AuthService`.
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:PO:GENERAL" sensitivity="INTERNAL">
# MEGA-028-API-001 Especificación de Producto (PO Spec)  
## 1. Resumen Ejecutivo y Alcance
Esta iniciativa tiene como objetivo implementar el servicio backend de autenticación basado en JSON Web Tokens (JWT), estableciendo contratos base de la API mediante OpenAPI. Proporciona una capa de seguridad robusta con hashing de contraseñas y control de acceso basado en roles (`cliente`, `soporte`), garantizando que los servicios expuestos cumplan con estándares de calidad, seguridad y testabilidad mediante Pytest.  
**Alcance:**
- Desarrollo de endpoints de autenticación (`/login`, `/refresh`, `/me`).
- Implementación de seguridad con Bearer JWT y validación estricta de roles.
- Generación y publicación del contrato OpenAPI (`auth_openapi.json`).
</untrusted_reference_doc>

<untrusted_reference_doc source="memory:QA:GENERAL" sensitivity="INTERNAL">
"status": "FAIL",
"code_evidence": "contracts/auth_openapi.json:4 ('MEGA-028 API - Servicio de Autenticación JWT', RefreshTokenRequest, INVALID_REFRESH_TOKEN) no coincide con main.py:12 ('MEGA-028 API - Backend Service API') ni backend/auth/schemas.py:18 (RefreshRequest).",
"gap": ""
}
]
},
"uxui": {
"status": "SKIPPED",
"score": 100,
"items": []
},
"arch": {
"status": "FAILED",
"score": 67,
"items": [
{
"id": "AR-1",
"requirement": "Hashing bcrypt con salt aleatorio y sin exponer contraseñas",
"status": "PASS",
"code_evidence": "backend/auth/service.py:26-34, backend/auth/schemas.py:32-38",
"gap": ""
},
{
"id": "AR-2",
"requirement": "HTTPBearer(auto_error=False) retornando 401 ante ausencia/invalidez de token",
"status": "PASS",
"code_evidence": "backend/auth/router.py:18-36",
"gap": ""
</untrusted_reference_doc>

## 4. EJECUCIÓN Y REGISTRO DE RESULTADOS (OBLIGATORIO)
1. **Ejecuta las pruebas reales en la terminal/navegador del IDE** (ej: `pytest -v`) y captura la salida real (`stdout`, `stderr` y `exit_code`).
2. **Realiza la auditoría línea por línea (Estilo CodeRabbit)** sobre los archivos implementados.
3. **Genera `.agentscontext/MEGA-028-API-001/4_QA_REPORT.json`** respetando EXACTAMENTE las 5 claves raíz obligatorias (`overall_status`, `test_execution`, `dod_audit`, `coderabbit_review`, `remediation_instructions`) con `total_tests` numérico y `dod_audit` como objeto con `po`, `uxui`, `arch`:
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
  python3 .agentscontext/ma_bridge.py submit-qa --issue MEGA-028-API-001
  ```

   - **Opción Rama Git (`GIT_BRANCH`):**
  Asegura que `.agentscontext/MEGA-028-API-001/4_QA_REPORT.json` esté guardado y ejecuta:
  ```bash
  git add .
  git commit -m "test(MEGA-028-API-001): submit qa report"
  git push origin main
  ```
  *(Luego pulsa 'Sincronizar Rama Git' en la plataforma)*

   - **Opción Registro en Estudio Web (`MANUAL_ZIP` / UI):**
  Copia o sube `.agentscontext/MEGA-028-API-001/4_QA_REPORT.json` en la pestaña de Auditoría QA de la aplicación web.

   *(Retrocompatibilidad terminal local: `python orchestrator.py --register-qa MEGA-028-API-001`)*