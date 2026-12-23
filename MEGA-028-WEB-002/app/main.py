import importlib
import pkgutil
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Constellation Federated API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
