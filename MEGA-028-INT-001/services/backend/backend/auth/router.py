from typing import Callable, Optional

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .schemas import (
    ErrorResponse,
    LoginRequest,
    RefreshRequest,
    RoleCheckResponse,
    SupportAccessResponse,
    TokenResponse,
    UserProfile,
    UserRole,
)
from .service import AuthHTTPException, auth_service

router = APIRouter(prefix="/api/auth", tags=["Auth"])
bearer_scheme = HTTPBearer(auto_error=False, scheme_name="BearerAuth")


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> UserProfile:
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):
        raise AuthHTTPException(
            status_code=401,
            detail="Token inválido o expirado",
            code="INVALID_TOKEN",
        )
    payload = auth_service.decode_token(
        credentials.credentials, expected_type="access"
    )
    return auth_service.get_user_profile(payload.sub)


def require_roles(*allowed_roles: UserRole) -> Callable[[UserProfile], UserProfile]:
    def _role_guard(current_user: UserProfile = Depends(get_current_user)) -> UserProfile:
        if current_user.role not in allowed_roles:
            raise AuthHTTPException(
                status_code=403,
                detail="No cuenta con los permisos necesarios para realizar la acción",
                code="FORBIDDEN_ROLE",
            )
        return current_user

    return _role_guard


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Credenciales inválidas"},
        422: {"model": ErrorResponse, "description": "Error de validación"},
    },
    summary="Autenticar usuario y emitir tokens JWT",
)
def login_endpoint(payload: LoginRequest) -> TokenResponse:
    user = auth_service.authenticate_user(payload.email, payload.password)
    return auth_service.issue_token_pair(user)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Refresh token inválido o expirado"},
        422: {"model": ErrorResponse, "description": "Error de validación"},
    },
    summary="Renovar sesión usando refresh_token",
)
def refresh_endpoint(payload: RefreshRequest) -> TokenResponse:
    return auth_service.refresh_session(payload.refresh_token)


@router.get(
    "/me",
    response_model=UserProfile,
    responses={
        401: {"model": ErrorResponse, "description": "Token ausente, inválido o expirado"},
    },
    summary="Obtener perfil del usuario autenticado",
)
def get_me_endpoint(
    current_user: UserProfile = Depends(get_current_user),
) -> UserProfile:
    return current_user


@router.get(
    "/soporte/check",
    response_model=RoleCheckResponse,
    operation_id="checkSoporteRoleAccess",
    responses={
        401: {"model": ErrorResponse, "description": "Token ausente, inválido o expirado"},
        403: {"model": ErrorResponse, "description": "El usuario autenticado no posee el rol requerido"},
    },
    summary="Verificar acceso exclusivo para rol soporte",
)
def check_soporte_role_access_endpoint(
    current_user: UserProfile = Depends(require_roles(UserRole.SOPORTE)),
) -> RoleCheckResponse:
    return RoleCheckResponse(
        authorized=True,
        email=current_user.email,
        role=current_user.role,
        message="Acceso autorizado para soporte",
    )


@router.get(
    "/support-only",
    response_model=SupportAccessResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Token ausente, inválido o expirado"},
        403: {"model": ErrorResponse, "description": "Permisos insuficientes"},
    },
    summary="Endpoint protegido exclusivo para rol soporte",
)
def support_only_endpoint(
    current_user: UserProfile = Depends(require_roles(UserRole.SOPORTE)),
) -> SupportAccessResponse:
    return SupportAccessResponse(
        status="ok",
        message="Acceso autorizado para rol soporte",
        role=current_user.role,
    )
