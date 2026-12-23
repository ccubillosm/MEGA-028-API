import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, Literal, Optional

import bcrypt
import jwt

from .schemas import TokenPayload, TokenResponse, UserInDB, UserProfile, UserRole

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "constellation-shared-jwt-secret-2026")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7
BCRYPT_ROUNDS = int(os.getenv("BCRYPT_ROUNDS", "12"))


class AuthHTTPException(Exception):
    def __init__(self, status_code: int, detail: str, code: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.code = code


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"), hashed_password.encode("utf-8")
    )


class UserRepository:
    def __init__(self) -> None:
        self._users_by_email: Dict[str, UserInDB] = {}
        self._users_by_id: Dict[str, UserInDB] = {}
        self._seed_default_users()

    def _seed_default_users(self) -> None:
        defaults = [
            UserInDB(
                id="usr-cliente-001",
                email="cliente_test@example.com",
                full_name="Cliente Test",
                role=UserRole.CLIENTE,
                hashed_password=hash_password("Password123!"),
                is_active=True,
            ),
            UserInDB(
                id="usr-soporte-001",
                email="soporte_test@example.com",
                full_name="Soporte Test",
                role=UserRole.SOPORTE,
                hashed_password=hash_password("Soporte123!"),
                is_active=True,
            ),
        ]
        for user in defaults:
            self._users_by_email[user.email.lower()] = user
            self._users_by_id[user.id] = user

    def get_by_email(self, email: str) -> Optional[UserInDB]:
        return self._users_by_email.get(email.lower())

    def get_by_id(self, user_id: str) -> Optional[UserInDB]:
        return self._users_by_id.get(user_id)


class AuthService:
    def __init__(
        self,
        repository: Optional[UserRepository] = None,
        secret_key: str = JWT_SECRET_KEY,
        algorithm: str = JWT_ALGORITHM,
        access_token_expire_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES,
        refresh_token_expire_days: int = REFRESH_TOKEN_EXPIRE_DAYS,
    ) -> None:
        self.repository = repository or UserRepository()
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
        self.refresh_token_expire_days = refresh_token_expire_days

    def create_token(
        self, user: UserInDB, token_type: Literal["access", "refresh"]
    ) -> str:
        now = datetime.now(timezone.utc)
        if token_type == "access":
            exp = now + timedelta(minutes=self.access_token_expire_minutes)
        else:
            exp = now + timedelta(days=self.refresh_token_expire_days)

        payload = {
            "sub": user.id,
            "email": user.email,
            "role": user.role.value,
            "token_type": token_type,
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
            "jti": str(uuid.uuid4()),
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def issue_token_pair(self, user: UserInDB) -> TokenResponse:
        access_token = self.create_token(user, token_type="access")
        refresh_token = self.create_token(user, token_type="refresh")
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=self.access_token_expire_minutes * 60,
        )

    def decode_token(
        self, token: str, expected_type: Literal["access", "refresh"]
    ) -> TokenPayload:
        try:
            raw_payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
            )
            payload = TokenPayload.model_validate(raw_payload)
        except Exception as exc:
            raise AuthHTTPException(
                status_code=401,
                detail="Token inválido o expirado",
                code="INVALID_TOKEN",
            ) from exc

        if payload.token_type != expected_type:
            raise AuthHTTPException(
                status_code=401,
                detail="Token inválido o expirado",
                code="INVALID_TOKEN_TYPE",
            )
        return payload

    def authenticate_user(self, email: str, password: str) -> UserInDB:
        user = self.repository.get_by_email(email)
        if (
            user is None
            or not user.is_active
            or not verify_password(password, user.hashed_password)
        ):
            raise AuthHTTPException(
                status_code=401,
                detail="Credenciales inválidas",
                code="INVALID_CREDENTIALS",
            )
        return user

    def refresh_session(self, refresh_token: str) -> TokenResponse:
        payload = self.decode_token(refresh_token, expected_type="refresh")
        user = self.repository.get_by_id(payload.sub)
        if user is None or not user.is_active:
            raise AuthHTTPException(
                status_code=401,
                detail="Token inválido o expirado",
                code="INVALID_TOKEN",
            )
        return self.issue_token_pair(user)

    def get_user_profile(self, user_id: str) -> UserProfile:
        user = self.repository.get_by_id(user_id)
        if user is None or not user.is_active:
            raise AuthHTTPException(
                status_code=401,
                detail="Token inválido o expirado",
                code="INVALID_TOKEN",
            )
        return UserProfile.model_validate(user)


auth_service = AuthService()
