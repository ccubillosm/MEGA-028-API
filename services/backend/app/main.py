import importlib
import pkgutil
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.auth.schemas import ErrorResponse
from backend.auth.service import AuthHTTPException

app = FastAPI(title="Constellation Federated API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AuthHTTPException)
async def auth_exception_handler(
    request: Request, exc: AuthHTTPException
) -> JSONResponse:
    body = ErrorResponse(
        detail=exc.detail,
        code=exc.code,
        status_code=exc.status_code,
    )
    return JSONResponse(status_code=exc.status_code, content=body.model_dump())


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    body = ErrorResponse(
        detail="Error de validación en la solicitud",
        code="VALIDATION_ERROR",
        status_code=422,
    )
    return JSONResponse(status_code=422, content=body.model_dump())


def _auto_mount_routers() -> None:
    routers_pkg = Path(__file__).resolve().parent / "routers"
    if not routers_pkg.is_dir():
        return
    for module_info in sorted(pkgutil.iter_modules([str(routers_pkg)]), key=lambda m: m.name):
        if module_info.name.startswith("_"):
            continue
        mod = importlib.import_module(f"app.routers.{module_info.name}")
        router_obj = getattr(mod, "router", None)
        if router_obj is not None:
            app.include_router(router_obj)


_auto_mount_routers()


@app.get("/health")
def health_check():
    return {"status": "ok"}
