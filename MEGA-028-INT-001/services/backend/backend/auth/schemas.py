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
    expires_in: int = Field(
        ..., description="Tiempo de expiración del access_token en segundos"
    )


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


class RoleCheckResponse(BaseModel):
    authorized: bool
    email: EmailStr
    role: UserRole
    message: str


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
