from fastapi import APIRouter

import json
from pathlib import Path

from fastapi import FastAPI

from backend.auth import auth_router

router = APIRouter()
router.include_router(auth_router)

app = FastAPI(
    title="MEGA-028 API - Backend Service API",
    description="Microservicio modular de backend con autenticación JWT y RBAC",
    version="1.0.0",
)
app.include_router(auth_router)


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
