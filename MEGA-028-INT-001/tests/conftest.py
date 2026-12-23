import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import pytest


def _find_free_port(preferred: int = 0) -> int:
    if preferred > 0:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", preferred)) != 0:
                return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for_port(port: int, proc: subprocess.Popen, log_path: Path, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            tail = log_path.read_text(encoding="utf-8", errors="ignore")[-2000:] if log_path.exists() else ""
            raise RuntimeError(
                f"El servidor en puerto {port} terminó prematuramente (exit={proc.returncode}). Log:\n{tail}"
            )
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.25)
    tail = log_path.read_text(encoding="utf-8", errors="ignore")[-2000:] if log_path.exists() else ""
    raise TimeoutError(f"Timeout ({timeout}s) esperando servidor en puerto {port}. Log:\n{tail}")


def _terminate_process_group(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    try:
        pgid = os.getpgid(proc.pid)
        os.killpg(pgid, signal.SIGTERM)
        proc.wait(timeout=5)
    except Exception:
        try:
            pgid = os.getpgid(proc.pid)
            os.killpg(pgid, signal.SIGKILL)
        except Exception:
            proc.kill()


def _detect_frontend_runtime(frontend_dir: Path) -> str:
    pkg_path = frontend_dir / "package.json"
    if not pkg_path.is_file():
        return "static"
    try:
        pkg = json.loads(pkg_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return "vite"
    deps = {}
    if isinstance(pkg.get("dependencies"), dict):
        deps.update(pkg["dependencies"])
    if isinstance(pkg.get("devDependencies"), dict):
        deps.update(pkg["devDependencies"])
    dev_script = str((pkg.get("scripts") or {}).get("dev") or "").lower()
    if "next" in deps or "next" in dev_script:
        return "next"
    if "vite" in deps or "vite" in dev_script:
        return "vite"
    return "static"


def _has_fullstack_api_routes(frontend_dir: Path) -> bool:
    return any(
        (frontend_dir / rel).is_dir()
        for rel in ("src/app/api", "app/api", "pages/api")
    )


def _resolve_backend_entry(backend_dir: Path) -> str:
    for rel, target in (
        ("app/main.py", "app.main:app"),
        ("main.py", "main:app"),
        ("src/main.py", "src.main:app"),
    ):
        if (backend_dir / rel).is_file():
            return target
    return "app.main:app"


def _find_extra_router_files(backend_dir: Path, entry: str) -> list[str]:
    entry_mod = entry.split(":", 1)[0]
    entry_file = backend_dir / f"{entry_mod.replace('.', '/')}.py"
    entry_text = entry_file.read_text(encoding="utf-8", errors="ignore") if entry_file.is_file() else ""
    extra: list[str] = []
    for p in sorted(backend_dir.glob("*_router.py")):
        if p.stem in entry_text:
            continue
        src = p.read_text(encoding="utf-8", errors="ignore")
        if "APIRouter" in src and "router" in src:
            extra.append(p.stem)
    return extra


def _build_backend_cmd(backend_py: str, backend_dir: Path, entry: str, port: int) -> list[str]:
    extra = _find_extra_router_files(backend_dir, entry)
    if not extra:
        return [backend_py, "-m", "uvicorn", entry, "--host", "127.0.0.1", "--port", str(port)]
    mod_name, app_attr = entry.split(":", 1)
    wrapper = Path(tempfile.gettempdir()) / f"ma_e2e_asgi_wrapper_{os.getpid()}.py"
    wrapper.write_text(
        "import importlib, uvicorn\n"
        f"app = getattr(importlib.import_module({mod_name!r}), {app_attr!r})\n"
        "existing = {(getattr(r, 'path', ''), tuple(sorted(getattr(r, 'methods', ()) or ()))) for r in getattr(app, 'routes', [])}\n"
        f"for name in {extra!r}:\n"
        "    try:\n"
        "        rtr = getattr(importlib.import_module(name), 'router', None)\n"
        "        if rtr is not None and not any((getattr(r, 'path', ''), tuple(sorted(getattr(r, 'methods', ()) or ()))) in existing for r in getattr(rtr, 'routes', [])):\n"
        "            app.include_router(rtr)\n"
        "    except Exception:\n"
        "        pass\n"
        f"uvicorn.run(app, host='127.0.0.1', port={port})\n",
        encoding="utf-8",
    )
    return [backend_py, str(wrapper)]


def _ensure_frontend_deps(frontend_dir: Path, runtime: str) -> None:
    bin_name = "next" if runtime == "next" else "vite"
    local_nm = frontend_dir / "node_modules"
    if (local_nm / ".bin" / bin_name).exists():
        return
    pkg_path = frontend_dir / "package.json"
    pkg_hash = hashlib.sha256(pkg_path.read_bytes()).hexdigest()[:16]
    cache_root = Path(tempfile.gettempdir()) / "ma_e2e_deps" / pkg_hash
    cache_nm = cache_root / "node_modules"
    if not (cache_nm / ".bin" / bin_name).exists():
        cache_root.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pkg_path, cache_root / "package.json")
        lock_path = frontend_dir / "package-lock.json"
        if lock_path.is_file():
            shutil.copy2(lock_path, cache_root / "package-lock.json")
        if cache_nm.exists():
            shutil.rmtree(cache_nm, ignore_errors=True)
        subprocess.run(
            ["npm", "install", "--prefer-offline", "--no-audit", "--no-fund"],
            cwd=str(cache_root),
            check=True,
            timeout=240,
        )
    if local_nm.is_symlink():
        local_nm.unlink()
    elif local_nm.exists():
        shutil.rmtree(local_nm, ignore_errors=True)
    try:
        local_nm.symlink_to(cache_nm, target_is_directory=True)
    except OSError:
        subprocess.run(
            ["npm", "install", "--prefer-offline", "--no-audit", "--no-fund"],
            cwd=str(frontend_dir),
            check=True,
            timeout=240,
        )


def _build_frontend_cmd(frontend_dir: Path, port: int) -> tuple[list[str], float, str]:
    runtime = _detect_frontend_runtime(frontend_dir)
    if runtime in ("next", "vite"):
        if shutil.which("npm") is None:
            pytest.skip("npm no está instalado en el contenedor actual.")
        _ensure_frontend_deps(frontend_dir, runtime)
        if runtime == "next":
            return (["npx", "next", "dev", "-H", "127.0.0.1", "-p", str(port)], 45.0, runtime)
        return (["npx", "vite", "--host", "127.0.0.1", "--port", str(port), "--strictPort"], 25.0, runtime)
    return ([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], 25.0, "static")


def _resolve_backend_python(backend_dir: Path) -> str:
    env_py = str(os.environ.get("E2E_BACKEND_PYTHON") or "").strip()
    if env_py and Path(env_py).is_file():
        return env_py
    req_path = backend_dir / "requirements.txt"
    if not req_path.is_file():
        return sys.executable
    req_hash = hashlib.sha256(
        f"{sys.platform}:{sys.version_info[:2]}:".encode("utf-8") + req_path.read_bytes()
    ).hexdigest()[:16]
    venv_dir = Path(tempfile.gettempdir()) / "ma_e2e_py_venvs" / req_hash
    venv_py = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    ready = venv_dir / ".ready"
    if venv_py.is_file() and ready.is_file():
        return str(venv_py)
    venv_dir.parent.mkdir(parents=True, exist_ok=True)
    if venv_dir.exists():
        shutil.rmtree(venv_dir, ignore_errors=True)
    uv_bin = shutil.which("uv")
    if uv_bin:
        subprocess.run([uv_bin, "venv", "--python", sys.executable, str(venv_dir)], check=True, timeout=60)
        subprocess.run(
            [uv_bin, "pip", "install", "--python", str(venv_py), "-r", str(req_path), "uvicorn"],
            check=True,
            timeout=180,
        )
    else:
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True, timeout=60)
        subprocess.run(
            [str(venv_py), "-m", "pip", "install", "-r", str(req_path), "uvicorn"],
            check=True,
            timeout=180,
        )
    ready.write_text(req_hash, encoding="utf-8")
    return str(venv_py)


@pytest.fixture(scope="session")
def backend_server(request):
    root_dir = Path(__file__).resolve().parent.parent
    backend_dir = root_dir / "services" / "backend"
    frontend_dir = root_dir / "services" / "frontend"
    if not backend_dir.is_dir():
        if frontend_dir.is_dir() and _has_fullstack_api_routes(frontend_dir):
            yield request.getfixturevalue("frontend_server")
            return
        pytest.skip("No existe services/backend en el workspace integrador.")

    port = _find_free_port(0)
    log_path = root_dir / "e2e_backend.log"
    entry = _resolve_backend_entry(backend_dir)
    backend_py = _resolve_backend_python(backend_dir)
    be_env = os.environ.copy()
    be_env.pop("DATABASE_URL", None)
    if be_env.get("E2E_BACKEND_DATABASE_URL"):
        be_env["DATABASE_URL"] = be_env["E2E_BACKEND_DATABASE_URL"]

    log_file = open(log_path, "w", encoding="utf-8")
    be_cmd = _build_backend_cmd(backend_py, backend_dir, entry, port)
    proc = subprocess.Popen(
        be_cmd,
        cwd=str(backend_dir),
        env=be_env,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    try:
        _wait_for_port(port, proc, log_path, timeout=20.0)
        yield f"http://127.0.0.1:{port}"
    finally:
        _terminate_process_group(proc)
        log_file.close()


@pytest.fixture(scope="session")
def frontend_server(request):
    root_dir = Path(__file__).resolve().parent.parent
    frontend_dir = root_dir / "services" / "frontend"
    if not frontend_dir.is_dir():
        pytest.skip("No existe services/frontend en el workspace integrador.")

    port = _find_free_port(0)
    log_path = root_dir / "e2e_frontend.log"
    env = os.environ.copy()

    backend_dir = root_dir / "services" / "backend"
    if backend_dir.is_dir():
        backend_url = request.getfixturevalue("backend_server")
        env.setdefault("VITE_API_URL", backend_url)
        env.setdefault("VITE_API_BASE_URL", backend_url)
        env.setdefault("BACKEND_API_URL", backend_url)
        env.setdefault("NEXT_PUBLIC_API_BASE_URL", backend_url)

    cmd, wait_timeout, _runtime = _build_frontend_cmd(frontend_dir, port)

    log_file = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(
        cmd,
        cwd=str(frontend_dir),
        env=env,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    try:
        _wait_for_port(port, proc, log_path, timeout=wait_timeout)
        yield f"http://127.0.0.1:{port}"
    finally:
        _terminate_process_group(proc)
        log_file.close()
