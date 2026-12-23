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
    Guard->>Service: decode_token(token, expected_type='access')
    activate Service
    Service-->>Guard: TokenPayload o AuthError
    deactivate Service
    deactivate Guard
    deactivate Router

    alt Access Token valido y usuario activo
        activate Router
        Router-->>Cliente: 200 OK UserProfile (id, email, full_name, role)
        deactivate Router
    else Token ausente, expirado o invalido
        activate Router
        Router-->>Cliente: 401 Unauthorized ErrorResponse
        deactivate Router
    end

    %% Flujo 3: Renovacion de sesion mediante Refresh Token
    Note over Cliente,Store: Flujo 3 - Refresh Token (POST /api/auth/refresh)
    Cliente->>Router: POST /api/auth/refresh { refresh_token }
    activate Router
    Router->>Service: refresh_session(refresh_token)
    activate Service
    Service->>Service: decode_token(refresh_token, expected_type='refresh')
    Service->>Store: get_by_id(payload.sub)
    activate Store
    Store-->>Service: UserInDB o None
    deactivate Store
    deactivate Service
    deactivate Router

    alt Refresh Token valido y usuario activo
        activate Router
        Router-->>Cliente: 200 OK TokenResponse (nuevos access_token y refresh_token)
        deactivate Router
    else Refresh Token invalido, expirado o de tipo access
        activate Router
        Router-->>Cliente: 401 Unauthorized ErrorResponse
        deactivate Router
    end

    %% Flujo 4: Validacion de permisos por rol (RBAC)
    Note over Cliente,Store: Flujo 4 - Control de Acceso por Rol (GET /api/auth/support-only)
    Cliente->>Router: GET /api/auth/support-only [Authorization: Bearer access_token]
    activate Router
    Router->>Guard: require_roles(UserRole.SOPORTE)
    activate Guard
    Guard-->>Router: Resultado de validacion de rol
    deactivate Guard
    deactivate Router

    alt Rol del JWT igual a soporte
        activate Router
        Router-->>Cliente: 200 OK SupportAccessResponse
        deactivate Router
    else Rol del JWT igual a cliente
        activate Router
        Router-->>Cliente: 403 Forbidden ErrorResponse (Permisos insuficientes)
        deactivate Router
    end

```

## 2. Contratos de Datos y Esquema de Estado

### 2.1 Enumeraciones y Modelos Pydantic (`backend/auth/schemas.py`)

Todos los modelos se definen con Pydantic v2 (`ConfigDict(extra="forbid")` en entradas y `from_attributes=True` en salidas) para garantizar validación estricta y generación exacta de `contracts/auth_openapi.json`.

```python
from enum import Enum
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRole(str, Enum):
    CLIENTE = "cliente"
    SOPORTE = "soporte"


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr = Field(..., examples=["cliente_test@example.com"])
    password: str = Field(..., min_length=1, examples=["Password123!"])


class RefreshRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    refresh_token: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(..., description="Tiempo de expiración del access_token en segundos")


class UserProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool = True


class SupportAccessResponse(BaseModel):
    status: Literal["ok"] = "ok"
    message: str
    role: UserRole


class ErrorResponse(BaseModel):
    detail: str
    code: str
    status_code: int


class TokenPayload(BaseModel):
    sub: str
    email: EmailStr
    role: UserRole
    token_type: Literal["access", "refresh"]
    iat: int
    exp: int
    jti: str


class UserInDB(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: UserRole
    hashed_password: str
    is_active: bool = True

```

### 2.2 Esquema de Seguridad, Estado y Configuración (`backend/auth/service.py`)

| Componente | Especificación Técnica | Regla de Negocio |
| --- | --- | --- |
| **Hashing de Contraseñas** | `bcrypt.hashpw` / `bcrypt.checkpw` con salt aleatorio (costo 12 en producción; configurable para tests). Nunca almacenar ni serializar texto plano ni `hashed_password` en respuestas HTTP. | BR-01 |
| **Firma JWT** | `PyJWT` (`HS256`). Clave secreta cargada desde `os.getenv("JWT_SECRET_KEY", "dev-only-secret-change-in-prod-32bytes")`. | BR-02 |
| **Expiración de Tokens** | `ACCESS_TOKEN_EXPIRE_MINUTES = 15` (`expires_in = 900`), `REFRESH_TOKEN_EXPIRE_DAYS = 7`. Campo `token_type` obligatorio (`"access"` vs `"refresh"`) para impedir uso cruzado. | BR-02 |
| **Esquema Bearer** | `HTTPBearer(auto_error=False, scheme_name="BearerAuth")`. Ante ausencia o formato inválido de `Authorization: Bearer {token}`, responder `401 Unauthorized` (evitando el `403` por defecto de `auto_error=True`). | BR-03 |
| **RBAC Dependency** | Fábrica `require_roles(*allowed_roles: UserRole)` encadenada a `get_current_user`. Si `user.role not in allowed_roles`, lanzar `AuthHTTPException(status_code=403, code="FORBIDDEN_ROLE", detail="No cuenta con los permisos necesarios para realizar la acción")`. | BR-04 |
| **Repositorio de Estado** | `UserRepository` en memoria con carga inicial determinista (usuarios semilla hasheados con bcrypt al inicializar): `cliente_test@example.com` (`Password123!`, rol `cliente`) y `soporte_test@example.com` (`Soporte123!`, rol `soporte`). | BR-01, BR-02 |
| **Contrato OpenAPI** | Archivo estático `contracts/auth_openapi.json` exportado directamente desde `app.openapi()` (OpenAPI 3.x), declarando `BearerAuth`, todos los endpoints bajo `/api/auth`, esquemas `TokenResponse`, `UserProfile`, `ErrorResponse`, `HTTPValidationError` y códigos `200`, `401`, `403`, `422`. | BR-05 |

### 2.3 Endpoints Expuestos

| Método | Ruta | Autenticación / Rol | Respuestas Documentadas |
| --- | --- | --- | --- |
| `POST` | `/api/auth/login` | Pública | `200` (`TokenResponse`), `401` (`ErrorResponse`), `422` (`ErrorResponse`) |
| `POST` | `/api/auth/refresh` | Pública (requiere `refresh_token` válido en body) | `200` (`TokenResponse`), `401` (`ErrorResponse`), `422` (`ErrorResponse`) |
| `GET` | `/api/auth/me` | `BearerAuth` (`cliente` o `soporte`) | `200` (`UserProfile`), `401` (`ErrorResponse`) |
| `GET` | `/api/auth/support-only` | `BearerAuth` + rol exclusivo `soporte` | `200` (`SupportAccessResponse`), `401` (`ErrorResponse`), `403` (`ErrorResponse`) |

## 3. Matriz de Trazabilidad (Gherkin -> Selectores data-testid -> Función/Handler)

| Escenario Gherkin | Selector data-testid Requerido | Evento / Acción | Resultado Esperado |
| --- | --- | --- | --- |
| Autenticación exitosa y obtención de perfil (Happy Path) | N/A (Backend API — Rutas `POST /api/auth/login` y `GET /api/auth/me`, Handlers `login_endpoint` y `get_me_endpoint`) | Envío de `POST /api/auth/login` con `cliente_test@example.com` y `Password123!`, seguido de `GET /api/auth/me` con header `Authorization: Bearer {access_token}` | HTTP `200` en login con `access_token`, `refresh_token` y `token_type="bearer"`; HTTP `200` en `/me` retornando `email="cliente_test@example.com"` y `role="cliente"` sin exponer contraseña ni hash |
| Rechazo de autenticación por credenciales inválidas (Edge Case) | N/A (Backend API — Ruta `POST /api/auth/login`, Handler `login_endpoint` y `AuthService.authenticate_user`) | Envío de `POST /api/auth/login` con `cliente_test@example.com` y `PasswordErronea!` | HTTP `401` con payload `ErrorResponse`: `detail="Credenciales inválidas"`, `code="INVALID_CREDENTIALS"`, `status_code=401` |
| Denegación de acceso por falta de permisos de rol (Edge Case) | N/A (Backend API — Ruta `GET /api/auth/support-only`, Dependencia `require_roles(UserRole.SOPORTE)`) | Envío de `GET /api/auth/support-only` usando `access_token` de un usuario autenticado con rol `cliente` | HTTP `403` con payload `ErrorResponse`: `detail="No cuenta con los permisos necesarios para realizar la acción"`, `code="FORBIDDEN_ROLE"`, `status_code=403` |
| Accesibilidad y cumplimiento del contrato OpenAPI (Requisito No Funcional) | N/A (Backend API — Artefacto `contracts/auth_openapi.json`, Función `export_auth_openapi`) | Generación/lectura de `contracts/auth_openapi.json` y verificación contra `app.openapi()` | El archivo existe, es JSON válido OpenAPI `3.x`, declara `BearerAuth` y documenta los esquemas de sesión, usuario, error y códigos HTTP `200`, `401`, `403` y `422` |

## 4. Archivos a Crear o Modificar en sandboxes/MEGA-028-API/

* **`backend/__init__.py`** *(Crear)*: Marca `backend` como paquete Python importable desde `main.py` y `pytest`.
* **`backend/auth/__init__.py`** *(Crear)*: Expone el router `auth_router`, dependencias `get_current_user` / `require_roles` y el servicio `auth_service`.
* **`backend/auth/schemas.py`** *(Crear)*: Define `UserRole`, `LoginRequest`, `RefreshRequest`, `TokenResponse`, `UserProfile`, `SupportAccessResponse`, `ErrorResponse`, `TokenPayload` y `UserInDB`.
* **`backend/auth/service.py`** *(Crear)*: Implementa hashing `bcrypt`, emisión/decodificación `PyJWT`, excepción tipada `AuthHTTPException`, `UserRepository` con usuarios semilla y `AuthService`.
* **`backend/auth/router.py`** *(Crear)*: Define `APIRouter(prefix="/api/auth", tags=["Auth"])`, el esquema `HTTPBearer(auto_error=False)`, las dependencias `get_current_user` y `require_roles`, y los endpoints `/login`, `/refresh`, `/me` y `/support-only`.
* **`main.py`** *(Modificar)*: Registra `auth_router`, configura los exception handlers globales (`AuthHTTPException` y `RequestValidationError`) para responder con el contrato `ErrorResponse` y expone una función utilitaria `export_auth_openapi()` sin alterar las rutas de smoke test existentes.
* **`contracts/auth_openapi.json`** *(Crear)*: Contrato declarativo OpenAPI 3.x generado desde `app.openapi()` con rutas, esquemas de sesión/usuario/error y respuestas `200`, `401`, `403` y `422`.
* **`backend/tests/__init__.py`** *(Crear)*: Marca `backend/tests` como paquete de pruebas.
* **`backend/tests/test_auth.py`** *(Crear)*: Suite completa de pruebas unitarias y de integración con `pytest` y `TestClient` cubriendo BR-01 a BR-05 y todos los escenarios Gherkin (login, refresh, `/me`, 401, 403, 422, hashing bcrypt y validación del archivo `contracts/auth_openapi.json`).
* **`pytest.ini`** *(Modificar)*: Asegurar que `pythonpath = .` y `testpaths` incluya tanto `tests` como `backend/tests` para ejecutar smoke tests existentes y los nuevos tests de autenticación en una sola corrida.
* **`tests/conftest.py`** *(Revisar / Mantener)*: Verificar compatibilidad con la instancia `app` en `main.py` sin romper `tests/test_smoke.py`.

## 5. Plan de Construcción Paso a Paso para el Agente Desarrollador

1. **Verificar dependencias y configuración del entorno:**
* Inspeccionar `main.py`, `pytest.ini`, `tests/conftest.py` y `tests/test_smoke.py` en `sandboxes/MEGA-028-API/`.
* Confirmar que están disponibles `fastapi`, `pydantic`, `email-validator`, `pyjwt`, `bcrypt`, `httpx` y `pytest`. Si falta alguno, instalarlo en el entorno del proyecto antes de codificar.


2. **Crear estructura de paquetes y esquemas Pydantic:**
* Crear `backend/__init__.py` y `backend/auth/__init__.py`.
* Implementar `backend/auth/schemas.py` con todos los modelos definidos en la Sección 2.1 (`UserRole`, `LoginRequest`, `RefreshRequest`, `TokenResponse`, `UserProfile`, `SupportAccessResponse`, `ErrorResponse`, `TokenPayload`, `UserInDB`).


3. **Implementar servicio de autenticación, hashing y repositorio:**
* Crear `backend/auth/service.py`.
* Implementar `AuthHTTPException(status_code: int, detail: str, code: str)` para estandarizar respuestas `401` y `403`.
* Implementar `hash_password` y `verify_password` usando `bcrypt` (`utf-8`).
* Implementar `UserRepository` con métodos `get_by_email` y `get_by_id`, inicializado con `cliente_test@example.com` (`Password123!`, rol `cliente`) y `soporte_test@example.com` (`Soporte123!`, rol `soporte`), almacenando únicamente `hashed_password`.
* Implementar `AuthService` con `create_token`, `issue_token_pair`, `decode_token`, `authenticate_user`, `refresh_session` y `get_user_profile`, validando expiración (`exp`), firma (`HS256`) y `token_type` (`"access"` vs `"refresh"`).


4. **Implementar router y dependencias de seguridad JWT/RBAC:**
* Crear `backend/auth/router.py` con `router = APIRouter(prefix="/api/auth", tags=["Auth"])` y `bearer_scheme = HTTPBearer(auto_error=False, scheme_name="BearerAuth")`.
* Implementar `get_current_user` validando la presencia del token Bearer y decodificándolo con `expected_type="access"`; ante cualquier fallo lanzar `AuthHTTPException(401, "Token inválido o expirado", "INVALID_TOKEN")`.
* Implementar la fábrica de dependencia `require_roles(*allowed_roles: UserRole)` que lance `AuthHTTPException(403, "No cuenta con los permisos necesarios para realizar la acción", "FORBIDDEN_ROLE")` cuando el rol del usuario no esté permitido.
* Declarar los endpoints `POST /login`, `POST /refresh`, `GET /me` y `GET /support-only` especificando explícitamente `response_model` y el diccionario `responses` para `401`, `403` y `422` usando `ErrorResponse`.


5. **Integrar en `main.py` y generar `contracts/auth_openapi.json`:**
* En `main.py`, registrar `auth_router` manteniendo intactas las rutas existentes requeridas por `tests/test_smoke.py`.
* Registrar exception handlers para `AuthHTTPException` y `RequestValidationError` devolviendo `ErrorResponse` con su código HTTP correspondiente (`401`, `403`, `422`).
* Implementar la función `export_auth_openapi(output_path: Path = Path("contracts/auth_openapi.json"))` que invoque `app.openapi()`, cree el directorio `contracts/` si no existe y escriba el JSON formateado con `indent=2, ensure_ascii=False`.
* Ejecutar `export_auth_openapi()` para materializar `contracts/auth_openapi.json`.


6. **Actualizar `pytest.ini` y construir la suite `backend/tests/test_auth.py`:**
* Ajustar `pytest.ini` agregando `pythonpath = .` y `testpaths = tests backend/tests`.
* Crear `backend/tests/__init__.py` y `backend/tests/test_auth.py` cubriendo:
* Login válido de `cliente` y `soporte` (`200`) y consulta posterior de `GET /api/auth/me` (`200`, verificando correo, rol y ausencia de `password`/`hashed_password`).
* Verificación de hashing `bcrypt` en `UserRepository` (hash distinto al texto plano y verificable con `verify_password`).
* Rechazo `401` por contraseña errónea (`detail == "Credenciales inválidas"`), usuario inexistente, falta de header `Authorization`, token corrupto y uso indebido de `refresh_token` en `/api/auth/me`.
* Flujo `POST /api/auth/refresh` exitoso (`200` con nuevo par de tokens) y rechazo `401` al enviar un `access_token` o token inválido.
* Validación `422` ante payload malformado en `/api/auth/login`.
* Control RBAC: rol `cliente` en `GET /api/auth/support-only` retorna `403`; rol `soporte` retorna `200`.
* Validación del contrato `contracts/auth_openapi.json`: existencia del archivo, versión OpenAPI `3.x`, presencia de todas las rutas `/api/auth/*`, esquemas `TokenResponse`, `UserProfile`, `ErrorResponse` y códigos `200`, `401`, `403` y `422`.




7. **Verificación final:**
* Ejecutar `pytest -v` en `sandboxes/MEGA-028-API/` y confirmar que pasan tanto `tests/test_smoke.py` como todos los casos de `backend/tests/test_auth.py` sin errores ni advertencias críticas.
* Confirmar que no se introdujo código de facturas, comprobantes ni tickets de soporte y que `contracts/auth_openapi.json` está sincronizado con el `app.openapi()` actual.