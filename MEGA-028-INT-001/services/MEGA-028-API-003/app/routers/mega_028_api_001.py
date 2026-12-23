from fastapi import APIRouter
router = APIRouter()

import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.auth import AuthHTTPException, auth_router
from backend.auth.schemas import ErrorResponse

app = FastAPI(
    title="MEGA-028 API - Backend Service API",
    description="Microservicio modular de backend con autenticación JWT y RBAC",
    version="1.0.0",
)

app.include_router(auth_router)


@router.exception_handler(AuthHTTPException)
async def auth_exception_handler(
    request: Request, exc: AuthHTTPException
) -> JSONResponse:
    body = ErrorResponse(
        detail=exc.detail,
        code=exc.code,
        status_code=exc.status_code,
    )
    return JSONResponse(status_code=exc.status_code, content=body.model_dump())


@router.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    body = ErrorResponse(
        detail="Error de validación en la solicitud",
        code="VALIDATION_ERROR",
        status_code=422,
    )
    return JSONResponse(status_code=422, content=body.model_dump())


def export_auth_openapi(
    output_path: Path = Path("contracts/auth_openapi.json"),
) -> Path:
    schema = app.openapi()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(schema, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return output_path


@router.get("/")
def read_root():
    return {"message": "Service operational", "status": "online"}


@router.get("/health")
def health_check():
    return {"status": "ok"}
