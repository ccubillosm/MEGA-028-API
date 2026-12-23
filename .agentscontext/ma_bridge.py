#!/usr/bin/env python3
"""MultiAgente Factory - CLI Bridge (.agentscontext/ma_bridge.py)."""

import os
import sys
import json
import argparse
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional

CONFIG_FILENAME = "ma_config.json"


def load_dotenv():
    """Carga variables desde .env local si existen (sin dependencias externas)."""
    here = Path(__file__).resolve().parent
    for env_path in (Path.cwd() / ".env", Path(".agentscontext/.env"), here / ".env", here.parent / ".env"):
        if not env_path.is_file():
            continue
        try:
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = (p.strip() for p in line.split("=", 1))
                if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
                    v = v[1:-1]
                if k and k not in os.environ:
                    os.environ[k] = v
        except Exception:
            pass
load_dotenv()


def find_config_path() -> Path:
    here = Path(__file__).resolve().parent
    for c in (Path(".agentscontext") / CONFIG_FILENAME, here / CONFIG_FILENAME, Path.cwd() / ".agentscontext" / CONFIG_FILENAME):
        if c.exists():
            return c
    return Path(".agentscontext") / CONFIG_FILENAME


def load_config() -> dict:
    cfg_path = find_config_path()
    if cfg_path.exists():
        try:
            return json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"[!] Error leyendo {cfg_path}: {e}", file=sys.stderr)
    return _bootstrap_config_from_example(cfg_path)


def save_config(cfg: dict) -> Path:
    cfg_path = find_config_path()
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    gi_path = cfg_path.parent / ".gitignore"
    if not gi_path.exists():
        gi_path.write_text("# MultiAgente secret and temporary files protector\nma_config.json\n.env\n*.tmp\n__pycache__/\n*.pyc\n", encoding="utf-8")
    return cfg_path


def make_request(method: str, url: str, token: str, data: dict = None) -> dict:
    headers = {"Accept": "application/json", "User-Agent": "MultiAgente-Bridge/2.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = None
    if data is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            if raw:
                try:
                    return json.loads(raw)
                except Exception:
                    return {"raw": raw}
            return {}
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode("utf-8", errors="replace")
        if e.code == 401:
            if token:
                parsed = urlsplit(url)
                _print_session_expired_notice(f"{parsed.scheme}://{parsed.netloc}" if parsed.scheme and parsed.netloc else url)
            else:
                print("[!] Credenciales inválidas (usuario o contraseña incorrectos).", file=sys.stderr)
            sys.exit(1)
        print(f"[!] Error HTTP {e.code} en {url}: {err_msg}", file=sys.stderr); sys.exit(1)
    except urllib.error.URLError as e:
        print(f"[!] Error de conexión en {url}: {e.reason}", file=sys.stderr); sys.exit(1)


import getpass, hmac, secrets, socket, time, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import quote, urlsplit

def _global_credentials_path() -> Path:
    return Path.home() / ".multiagente" / "credentials.json"

def _normalize_api_url(url: str) -> str:
    return str(url or "").strip().rstrip("/")

def _chmod_quiet(path: Path, mode: int) -> None:
    try: os.chmod(path, mode)
    except OSError: pass

def _load_global_credentials() -> dict:
    path = _global_credentials_path()
    if not path.is_file():
        return {"default_api_url": "", "hosts": {}}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            hosts = raw.get("hosts")
            return {"default_api_url": _normalize_api_url(raw.get("default_api_url") or ""), "hosts": hosts if isinstance(hosts, dict) else {}}
    except Exception:
        pass
    return {"default_api_url": "", "hosts": {}}

def _save_global_credentials(data: dict) -> Path:
    path = _global_credentials_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    _chmod_quiet(path.parent, 0o700)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    _chmod_quiet(path, 0o600)
    return path

def _save_host_credentials(api_url: str, token: str, username: Optional[str] = None, default_model: Optional[str] = None, expires_at: Optional[str] = None, token_prefix: Optional[str] = None) -> Path:
    norm_url = _normalize_api_url(api_url)
    creds = _load_global_credentials()
    hosts = creds.setdefault("hosts", {})
    prev = hosts.get(norm_url) if isinstance(hosts.get(norm_url), dict) else {}
    prefix = token_prefix if token_prefix is not None else (token[:14] if token.startswith("maf_cli_") else prev.get("token_prefix", ""))
    hosts[norm_url] = {
        "token": token,
        "username": username if username is not None else prev.get("username"),
        "default_model": default_model if default_model is not None else prev.get("default_model"),
        "expires_at": expires_at if expires_at is not None else prev.get("expires_at"),
        "token_prefix": prefix,
    }
    creds["default_api_url"] = norm_url
    return _save_global_credentials(creds)

def _resolve_default_model(args, cfg: dict, api_url: Optional[str] = None) -> Optional[str]:
    cli_model = getattr(args, "model", None) or os.environ.get("MA_ANTIGRAVITY_MODEL")
    if cli_model:
        return cli_model
    creds = _load_global_credentials()
    target_url = _normalize_api_url(api_url or getattr(args, "api_url", None) or os.environ.get("MA_API_URL") or cfg.get("api_url") or creds.get("default_api_url") or "")
    hosts = creds.get("hosts") or {}
    host_entry = hosts.get(target_url) if target_url and isinstance(hosts.get(target_url), dict) else {}
    return host_entry.get("default_model") or cfg.get("default_model")

def _print_session_expired_notice(api_url: str) -> None:
    target = _normalize_api_url(api_url) or "http://localhost:8000"
    print(
        f"[!] No hay sesión CLI vigente para {target} (token ausente, expirado o revocado).\n"
        f"    Autoriza este equipo una sola vez ejecutando:\n"
        f"      python3 .agentscontext/ma_bridge.py login --api-url {target}\n"
        f"    (En servidores sin navegador: python3 .agentscontext/ma_bridge.py login --no-browser --api-url {target})",
        file=sys.stderr,
    )

def _resolve_auth(args, need_key: Optional[str] = "issue"):
    cfg = load_config()
    creds = _load_global_credentials()
    hosts = creds.get("hosts") or {}
    api_url = _normalize_api_url(getattr(args, "api_url", None) or os.environ.get("MA_API_URL") or cfg.get("api_url") or creds.get("default_api_url") or "http://localhost:8000")
    host_entry = hosts.get(api_url) if isinstance(hosts.get(api_url), dict) else {}
    token = getattr(args, "token", None) or os.environ.get("MA_SYNC_TOKEN") or host_entry.get("token") or cfg.get("sync_token") or ""
    if not token:
        _print_session_expired_notice(api_url)
        sys.exit(1)
    if need_key is None:
        return cfg, api_url, token, None
    env_k, arg_k, cfg_k = ("MA_ISSUE_KEY", "issue", "issue_key") if need_key == "issue" else ("MA_PROJECT_CODE", "project", "project_code")
    val = getattr(args, arg_k, None) or os.environ.get(env_k) or cfg.get(cfg_k)
    if not val:
        print(f"[!] Faltan parámetros requeridos: --{arg_k} (o configúralos en .env o login)", file=sys.stderr)
        sys.exit(1)
    return cfg, api_url, token, val

def _build_allowed_origins(frontend_url: str) -> set:
    parsed = urlsplit(frontend_url)
    origins = {f"{parsed.scheme}://{parsed.netloc}"} if parsed.scheme and parsed.netloc else set()
    host = (parsed.hostname or "").lower()
    port_suffix = f":{parsed.port}" if parsed.port else ""
    if host in ("localhost", "127.0.0.1") and parsed.scheme:
        origins.update({f"{parsed.scheme}://localhost{port_suffix}", f"{parsed.scheme}://127.0.0.1{port_suffix}"})
    elif parsed.scheme == "http" and parsed.netloc:
        origins.add(f"https://{parsed.netloc}")
    return origins

def _run_browser_login(api_url: str, frontend_url: str, device_name: str, model: Optional[str]) -> dict:
    allowed_origins = _build_allowed_origins(frontend_url)
    state, state_box = secrets.token_urlsafe(24), {"done": False, "payload": None}

    class _CallbackServer(HTTPServer):
        allow_reuse_address = True

    class _CallbackHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args): pass

        def _send_json(self, code: int, body: dict, origin: Optional[str] = None):
            raw = json.dumps(body).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            if origin:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _validate_cb(self):
            if urlsplit(self.path).path != "/callback":
                self._send_json(404, {"error": "not_found"})
                return False, None
            origin = (self.headers.get("Origin") or "").strip()
            if origin and origin not in allowed_origins:
                self._send_json(403, {"error": "origin_not_allowed"})
                return False, None
            return True, origin or None

        def do_OPTIONS(self):
            ok, origin = self._validate_cb()
            if not ok: return
            self.send_response(204)
            if origin:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_POST(self):
            ok, origin = self._validate_cb()
            if not ok: return
            try: content_len = int(self.headers.get("Content-Length", "0"))
            except ValueError: return self._send_json(400, {"error": "invalid_content_length"}, origin=origin)
            if content_len <= 0 or content_len > 16384:
                return self._send_json(413 if content_len > 16384 else 400, {"error": "invalid_payload_size"}, origin=origin)
            try: data = json.loads(self.rfile.read(content_len).decode("utf-8"))
            except Exception: return self._send_json(400, {"error": "invalid_json"}, origin=origin)
            if not isinstance(data, dict) or not hmac.compare_digest(str(data.get("state") or ""), state):
                return self._send_json(403, {"error": "invalid_state"}, origin=origin)
            if not str(data.get("token") or "").strip():
                return self._send_json(400, {"error": "missing_token"}, origin=origin)
            state_box["payload"], state_box["done"] = data, True
            self._send_json(200, {"ok": True}, origin=origin)

        def do_GET(self):
            self._send_json(404, {"error": "not_found"})

    server = _CallbackServer(("127.0.0.1", 0), _CallbackHandler)
    server.timeout = 1.0
    cb_url = f"http://127.0.0.1:{server.server_address[1]}/callback"
    auth_url = f"{frontend_url}/cli-auth?callback={quote(cb_url, safe='')}&state={quote(state, safe='')}&api_url={quote(api_url, safe='')}&device={quote(device_name, safe='')}" + (f"&model={quote(model, safe='')}" if model else "")
    print(f"[*] Abriendo navegador para autorizar este equipo en {frontend_url}...\n    Si no se abre automáticamente, visita:\n    {auth_url}")
    try: webbrowser.open(auth_url)
    except Exception: pass
    deadline = time.monotonic() + 180
    try:
        while not state_box["done"] and time.monotonic() < deadline:
            server.handle_request()
    finally:
        server.server_close()
    if not state_box["done"] or not state_box["payload"]:
        print("[!] Tiempo de espera agotado (180s) esperando autorización en el navegador.", file=sys.stderr)
        sys.exit(1)
    return state_box["payload"]

def cmd_login(args):
    cfg_path = find_config_path()
    config_exists = cfg_path.exists()
    cfg = load_config() if config_exists else {}
    creds = _load_global_credentials()
    api_url = _normalize_api_url(getattr(args, "api_url", None) or os.environ.get("MA_API_URL") or cfg.get("api_url") or creds.get("default_api_url") or "http://localhost:8000")
    model = getattr(args, "model", None) or os.environ.get("MA_ANTIGRAVITY_MODEL")
    device_name = getattr(args, "device", None) or socket.gethostname()
    username, expires_at = None, None
    if getattr(args, "token", None):
        creds_path = _save_host_credentials(api_url, args.token.strip(), default_model=model)
    elif getattr(args, "no_browser", False):
        username_in, password_in = input("Usuario: ").strip(), getpass.getpass("Contraseña: ")
        days_arg = getattr(args, "days", None)
        if days_arg is None:
            raw_days = input("Duración en días [90, 0=sin expiración]: ").strip()
            try: days_arg = 90 if raw_days == "" else int(raw_days)
            except ValueError:
                print("[!] Duración inválida.", file=sys.stderr)
                sys.exit(1)
        payload = {"username": username_in, "password": password_in, "device_name": device_name, "expires_in_days": None if days_arg == 0 else days_arg}
        if model: payload["default_model"] = model
        res = make_request("POST", f"{api_url}/api/v1/auth/cli-tokens/exchange", "", payload)
        username, expires_at = res.get("username"), res.get("expires_at")
        creds_path = _save_host_credentials(api_url, res["raw_token"], username=username, default_model=res.get("default_model") or model, expires_at=expires_at, token_prefix=res.get("token_prefix"))
    else:
        default_fe = "http://localhost:3000" if api_url in ("http://localhost:8000", "http://127.0.0.1:8000") else api_url
        frontend_url = _normalize_api_url(getattr(args, "frontend_url", None) or os.environ.get("MA_FRONTEND_URL") or cfg.get("frontend_url") or default_fe)
        cb = _run_browser_login(api_url, frontend_url, device_name, model)
        username, expires_at = cb.get("username"), cb.get("expires_at")
        creds_path = _save_host_credentials(api_url, str(cb["token"]).strip(), username=username, default_model=cb.get("default_model") or model, expires_at=expires_at, token_prefix=cb.get("token_prefix"))

    project, issue = getattr(args, "project", None) or os.environ.get("MA_PROJECT_CODE"), getattr(args, "issue", None) or os.environ.get("MA_ISSUE_KEY")
    cfg.pop("sync_token", None)
    if config_exists or project or issue:
        cfg["api_url"] = api_url
        if project: cfg["project_code"] = project
        if issue: cfg["issue_key"] = issue
        if model: cfg["default_model"] = model
        saved_cfg = save_config(cfg)
        try:
            import subprocess
            subprocess.run(["git", "update-index", "--assume-unchanged", str(saved_cfg)], capture_output=True)
        except Exception:
            pass
    print(f"[+] Credenciales guardadas en {creds_path} (0600)\n    API URL : {api_url}\n    Usuario : {username or '(token directo)'}\n    Expira  : {expires_at or 'Sin expiración'}")

def cmd_whoami(args):
    cfg, api_url, token, _ = _resolve_auth(args, need_key=None)
    res = make_request("GET", f"{api_url}/api/v1/auth/cli-tokens/me", token)
    model, days_rem = _resolve_default_model(args, cfg, api_url=api_url), res.get("days_remaining")
    exp_str = f"{res.get('expires_at') or 'Sin expiración'}" + (f" ({days_rem} días restantes)" if isinstance(days_rem, int) and not isinstance(days_rem, bool) else "")
    tok_label = f"{res['token_name']} ({res['token_prefix']})" if res.get("token_name") and res.get("token_prefix") else (res.get("token_name") or res.get("token_prefix") or "(JWT)")
    print(f"[+] Sesión CLI activa\n    Usuario : {res.get('username')}\n    Servidor: {api_url}\n    Tipo    : {res.get('auth_type')}\n    Token   : {tok_label}\n    Modelo  : {model or '(ninguno)'}\n    Expira  : {exp_str}")
    if isinstance(days_rem, int) and not isinstance(days_rem, bool) and days_rem <= 7:
        print(f"[!] Tu token CLI vence en {days_rem} día(s). Renuévalo con:\n    python3 .agentscontext/ma_bridge.py login --api-url {api_url}")

_FORBIDDEN_GIT_PREFIXES = (
    ".agentscontext/",
    ".antigravity/",
    "PROJECT_CONTEXT.md",
    "MISSION_CONTROL.md",
)


def _is_forbidden_delivery_path(path: str) -> bool:
    norm = (path or "").replace("\\", "/").strip()
    if norm.startswith("./"):
        norm = norm[2:]
    norm = norm.lstrip("/")
    if not norm:
        return True
    if norm == ".DS_Store" or norm.endswith("/.DS_Store"):
        return True
    return any(norm == p.rstrip("/") or norm.startswith(p) for p in _FORBIDDEN_GIT_PREFIXES)


def _run_git(args_list: list) -> tuple:
    import subprocess
    try:
        proc = subprocess.run(
            ["git", *args_list],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return proc.returncode, (proc.stdout or "").strip(), (proc.stderr or "").strip()
    except Exception as exc:
        return 1, "", str(exc)


def collect_git_delivery_metadata(base_branch: str = "main") -> dict:
    """Recolecta rama actual, SHA HEAD y archivos cambiados filtrando rutas prohibidas."""
    base = (base_branch or "main").strip() or "main"
    rc_b, branch_out, _ = _run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    git_branch = branch_out if rc_b == 0 and branch_out and branch_out != "HEAD" else ""

    rc_s, sha_out, _ = _run_git(["rev-parse", "HEAD"])
    head_sha = sha_out if rc_s == 0 and sha_out else ""

    rc_mb, base_sha_out, _ = _run_git(["merge-base", f"origin/{base}", "HEAD"])
    if rc_mb != 0 or not base_sha_out:
        rc_mb, base_sha_out, _ = _run_git(["merge-base", base, "HEAD"])
    if rc_mb != 0 or not base_sha_out:
        rc_mb, base_sha_out, _ = _run_git(["rev-parse", f"origin/{base}"])
    base_sha = base_sha_out if rc_mb == 0 and base_sha_out else ""

    files_created = []
    files_patched = []
    rc_d, diff_out, _ = _run_git(["diff", "--name-status", f"origin/{base}...HEAD"])
    if rc_d != 0:
        rc_d, diff_out, _ = _run_git(["diff", "--name-status", f"{base}...HEAD"])
    if rc_d == 0 and diff_out:
        for line in diff_out.splitlines():
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            status_code = parts[0].strip().upper()
            file_path = parts[-1].strip()
            if _is_forbidden_delivery_path(file_path):
                continue
            if status_code.startswith("A"):
                files_created.append(file_path)
            elif status_code.startswith(("M", "R", "C")):
                files_patched.append(file_path)

    return {
        "git_branch": git_branch,
        "base_branch": base,
        "base_sha": base_sha,
        "head_sha": head_sha,
        "changed_files": {
            "files_created": files_created,
            "files_patched": files_patched,
        },
    }


def ensure_remote_branch_pushed(branch: str, auto_push: bool = False) -> dict:
    """Verifica si HEAD existe en origin/<branch> y opcionalmente ejecuta git push."""
    clean_branch = (branch or "").strip()
    if not clean_branch or clean_branch in ("main", "master", "HEAD"):
        return {"pushed": False, "warning": None, "error": None}

    rc_local, local_sha, _ = _run_git(["rev-parse", "HEAD"])
    if rc_local != 0 or not local_sha:
        return {"pushed": False, "warning": None, "error": None}

    rc_remote, remote_sha, _ = _run_git(["rev-parse", f"origin/{clean_branch}"])
    if rc_remote == 0 and remote_sha == local_sha:
        return {"pushed": True, "warning": None, "error": None}

    if auto_push:
        print(f"[*] Publicando rama '{clean_branch}' en origin...")
        rc_push, _, err_push = _run_git(["push", "-u", "origin", clean_branch])
        if rc_push == 0:
            print(f"[+] Rama '{clean_branch}' publicada en origin.")
            return {"pushed": True, "warning": None, "error": None}
        warn = f"No se pudo ejecutar git push origin {clean_branch}: {err_push}"
        print(f"[!] {warn}", file=sys.stderr)
        return {"pushed": False, "warning": warn, "error": err_push}

    warn = (
        f"La rama '{clean_branch}' tiene commits locales sin publicar en origin/{clean_branch}. "
        f"Ejecuta `git push origin {clean_branch}` o usa `--push` para que el PR refleje el último código."
    )
    print(f"[!] {warn}", file=sys.stderr)
    return {"pushed": False, "warning": warn, "error": None}


def _has_git_remote_origin() -> bool:
    rc_wt, out_wt, _ = _run_git(["rev-parse", "--is-inside-work-tree"])
    if rc_wt != 0 or out_wt.lower() != "true":
        return False
    rc_rem, out_rem, _ = _run_git(["remote", "get-url", "origin"])
    return rc_rem == 0 and bool(out_rem)


def _list_dirty_productive_files() -> list:
    import re
    rc_st, st_out, _ = _run_git(["status", "--porcelain"])
    if rc_st != 0 or not st_out:
        return []
    dirty = []
    for line in st_out.splitlines():
        if len(line) < 3:
            continue
        # _run_git aplica .strip(), lo que puede recortar el espacio inicial de la primera línea (" M path" -> "M path")
        raw_path = re.sub(r"^[ MADRCU?!]{1,2}\s+", "", line).strip()
        if " -> " in raw_path:
            raw_path = raw_path.split(" -> ", 1)[1].strip()
        if raw_path.startswith('"') and raw_path.endswith('"') and len(raw_path) >= 2:
            raw_path = raw_path[1:-1]
        if raw_path and not _is_forbidden_delivery_path(raw_path):
            dirty.append(raw_path)
    return dirty


def preflight_git_delivery(
    issue: str,
    base_branch: str = "main",
    git_meta: dict = None,
    auto_push: bool = True,
    allow_dirty: bool = False,
) -> dict:
    """Valida rama dedicada, árbol limpio, commits adelante de base y publicación en origin."""
    if not _has_git_remote_origin():
        return {"ok": True, "skipped": True, "pushed": False}
    meta = git_meta if isinstance(git_meta, dict) else collect_git_delivery_metadata(base_branch)
    base = (base_branch or meta.get("base_branch") or "main").strip() or "main"
    active_branch = (meta.get("git_branch") or "").strip()
    protected = {base.lower(), "main", "master", "head"}
    if not active_branch or active_branch.lower() in protected:
        print(
            f"[!] Estás en la rama protegida '{active_branch or 'HEAD'}'. Crea y publica la rama de la iniciativa antes de reportar:\n"
            f"    git checkout -b feat/{issue}\n"
            f"    git add <archivos_productivos> && git commit -m \"feat({issue}): ...\"\n"
            f"    git push -u origin feat/{issue}",
            file=sys.stderr,
        )
        sys.exit(1)

    dirty = _list_dirty_productive_files()
    if dirty and not allow_dirty:
        preview = "\n    - ".join(dirty[:12])
        extra = f"\n    ... (+{len(dirty) - 12} más)" if len(dirty) > 12 else ""
        print(
            f"[!] Hay {len(dirty)} archivo(s) productivo(s) sin commit en '{active_branch}':\n    - {preview}{extra}\n"
            f"    Haz `git add <archivos> && git commit -m \"feat({issue}): ...\"` antes de reportar (o usa `--allow-dirty` para omitir).",
            file=sys.stderr,
        )
        sys.exit(1)

    rc_cnt, cnt_out, _ = _run_git(["rev-list", "--count", f"origin/{base}..HEAD"])
    if rc_cnt != 0:
        rc_cnt, cnt_out, _ = _run_git(["rev-list", "--count", f"{base}..HEAD"])
    if rc_cnt == 0 and cnt_out.isdigit() and int(cnt_out) == 0:
        print(
            f"[!] La rama '{active_branch}' no tiene commits nuevos por delante de '{base}'.\n"
            f"    Registra tus cambios con `git commit` antes de enviar la entrega para poder abrir el Pull Request.",
            file=sys.stderr,
        )
        sys.exit(1)

    rc_f, _, _ = _run_git(["fetch", "origin", base])
    if rc_f == 0:
        rc_bh, bh_out, _ = _run_git(["rev-list", "--count", f"HEAD..origin/{base}"])
        if rc_bh == 0 and bh_out.isdigit() and int(bh_out) > 0:
            print(
                f"[!] Aviso Git: 'origin/{base}' avanzó {bh_out} commit(s) mientras trabajabas. "
                f"Recomendado actualizar antes del PR: git rebase origin/{base} && git push --force-with-lease origin {active_branch}",
                file=sys.stderr,
            )

    push_res = ensure_remote_branch_pushed(active_branch, auto_push=auto_push)
    return {"ok": True, "skipped": False, **push_res}


def _add_git_delivery_args(p, with_draft: bool = False):
    p.add_argument("--push", dest="push", action="store_true", default=True, help="Publica la rama en origin antes de reportar (default: activo en ramas feat/*)")
    p.add_argument("--no-push", dest="push", action="store_false", help="No ejecutar git push automático")
    p.add_argument("--allow-dirty", action="store_true", default=False, help="Permitir archivos productivos sin commit")
    if with_draft:
        p.add_argument("--draft", action="store_true", default=False, help="Solicitar creación de PR en modo Draft")


def _print_pr_feedback(res: dict):
    pr_url = res.get("pr_url")
    pr_number = res.get("pr_number")
    if pr_url or pr_number:
        label = f"PR #{pr_number}" if pr_number else "Pull Request"
        print(f"    {label}: {pr_url or '(abierto)'}")
    err_code = res.get("pr_open_error_code")
    if err_code:
        err_msg = res.get("pr_error_message") or "No se pudo abrir el PR automáticamente."
        print(f"[!] Aviso PR ({err_code}): {err_msg} — Ábrelo manualmente desde Studio o configura tu Git PAT.", file=sys.stderr)


_LOCAL_GIT_EXCLUDE_ENTRIES = (
    ".agentscontext/*/",
    ".agentscontext/ma_config.json",
    ".agentscontext/.env",
    ".agentscontext/*.tmp",
    ".antigravity/rules.md",
    "PROJECT_CONTEXT.md",
)


def _ensure_local_git_exclude() -> None:
    """Agrega exclusiones efímeras de MultiAgente en `.git/info/exclude` sin alterar `.gitignore`."""
    rc, common_dir, _ = _run_git(["rev-parse", "--git-common-dir"])
    if rc != 0 or not common_dir:
        return
    try:
        exclude_path = Path(common_dir) / "info" / "exclude"
        exclude_path.parent.mkdir(parents=True, exist_ok=True)
        existing = exclude_path.read_text(encoding="utf-8", errors="replace") if exclude_path.exists() else ""
        existing_lines = {ln.strip() for ln in existing.splitlines() if ln.strip()}
        missing = [e for e in _LOCAL_GIT_EXCLUDE_ENTRIES if e not in existing_lines]
        if missing:
            prefix = existing.rstrip() + "\n\n# MultiAgente local runtime excludes\n" if existing.strip() else "# MultiAgente local runtime excludes\n"
            exclude_path.write_text(prefix + "\n".join(missing) + "\n", encoding="utf-8")
    except Exception:
        pass


def _bootstrap_config_from_example(cfg_path: Path) -> dict:
    """Si falta ma_config.json, lo inicializa localmente desde ma_config.example.json (ignorado en Git)."""
    example_path = cfg_path.parent / "ma_config.example.json"
    if not example_path.is_file():
        return {}
    try:
        data = json.loads(example_path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data["sync_token"] = ""
            save_config(data)
            return data
    except Exception:
        pass
    return {}


def _warn_if_base_branch_stale(base_branch: str = "main", issue: str = "") -> None:
    """Advierte (sin bloquear) si la rama base local quedó detrás de origin o si estás en otra rama feat/*."""
    if not _has_git_remote_origin():
        return
    base = (base_branch or "main").strip() or "main"
    rc_cur, cur_branch, _ = _run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    if rc_cur == 0 and cur_branch and cur_branch.startswith("feat/") and issue and cur_branch != f"feat/{issue}":
        print(f"[!] Aviso Git: estás en '{cur_branch}' trabajando sobre {issue}. Recomendado sincronizar '{base}' y crear 'feat/{issue}'.", file=sys.stderr)
    rc_behind, behind_cnt, _ = _run_git(["rev-list", "--count", f"{base}..origin/{base}"])
    if rc_behind == 0 and behind_cnt.isdigit() and int(behind_cnt) > 0:
        print(f"[!] Aviso Git: tu rama local '{base}' está {behind_cnt} commit(s) detrás de 'origin/{base}'. Ejecuta: git checkout {base} && git pull --ff-only origin {base}", file=sys.stderr)


def _auto_sync_workspace_for_issue(base_branch: str = "main", issue: str = "", sync_branch: bool = True) -> dict:
    """Sincroniza origin/<base> y posiciona feat/<issue> sobre origin/<base> si el árbol productivo está limpio."""
    if not sync_branch or not _has_git_remote_origin():
        _warn_if_base_branch_stale(base_branch, issue)
        return {"synced": False, "reason": "skipped"}

    base = (base_branch or "main").strip() or "main"
    dirty = _list_dirty_productive_files()
    if dirty:
        print(f"[!] Auto-sync Git omitido: hay {len(dirty)} archivo(s) productivo(s) sin commit. Haz commit o stash para sincronizar '{base}'.", file=sys.stderr)
        _warn_if_base_branch_stale(base, issue)
        return {"synced": False, "reason": "dirty"}

    rc_fetch, _, err_fetch = _run_git(["fetch", "origin", base])
    if rc_fetch != 0:
        print(f"[!] Aviso Git: no se pudo ejecutar git fetch origin {base}: {err_fetch}", file=sys.stderr)
        return {"synced": False, "reason": "fetch_failed"}

    rc_cur, cur_branch, _ = _run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    if rc_cur == 0 and cur_branch == base:
        _run_git(["merge", "--ff-only", f"origin/{base}"])
    else:
        _run_git(["fetch", "origin", f"{base}:{base}"])

    clean_issue = (issue or "").strip()
    if not clean_issue:
        return {"synced": True, "branch": cur_branch}

    target = f"feat/{clean_issue}"
    rc_ex, _, _ = _run_git(["rev-parse", "--verify", f"refs/heads/{target}"])
    has_own_commits = False
    if rc_ex == 0:
        rc_a, ahead_out, _ = _run_git(["rev-list", "--count", f"origin/{base}..{target}"])
        has_own_commits = rc_a == 0 and ahead_out.isdigit() and int(ahead_out) > 0

    if has_own_commits:
        if cur_branch != target:
            _run_git(["checkout", target])
        rc_bh, bh_out, _ = _run_git(["rev-list", "--count", f"{target}..origin/{base}"])
        if rc_bh == 0 and bh_out.isdigit() and int(bh_out) > 0:
            print(f"[!] Rama existente '{target}' preservada, pero 'origin/{base}' está {bh_out} commit(s) adelante (considera `git rebase origin/{base}`).", file=sys.stderr)
        else:
            print(f"[+] Rama existente '{target}' activa y al día con 'origin/{base}'.")
        return {"synced": True, "branch": target, "preserved_existing": True}

    rc_co, _, err_co = _run_git(["checkout", "-B", target, f"origin/{base}"])
    if rc_co == 0:
        _, short_sha, _ = _run_git(["rev-parse", "--short", "HEAD"])
        print(f"[+] Workspace sincronizado: rama '{target}' posicionada sobre 'origin/{base}' ({short_sha}).")
        return {"synced": True, "branch": target, "base_sha": short_sha}
    print(f"[!] No se pudo crear/posicionar '{target}' sobre 'origin/{base}': {err_co}", file=sys.stderr)
    return {"synced": False, "reason": "checkout_failed"}

_EXCLUDED_DELIVERY_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".next",
    "dist",
    "build",
    ".agentscontext",
    ".antigravity",
}

_EXCLUDED_DELIVERY_FILES = {
    ".DS_Store",
    "1_PO_SPEC.md",
    "2A_UXUI_SPEC.md",
    "2B_IMPLEMENTATION_PLAN.md",
    "3_DEV_TASK.md",
    "UI_PROTOTYPE.html",
    "PROJECT_CONTEXT.md",
    "MISSION_CONTROL.md",
}

_BINARY_DELIVERY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".pdf",
    ".zip", ".tar", ".gz", ".whl", ".so", ".dylib", ".dll", ".exe",
    ".pyc", ".pyo", ".woff", ".woff2", ".ttf", ".eot",
    ".mp3", ".mp4", ".mov", ".prg", ".p", ".bin", ".d64", ".tap",
}

_ROOT_MANIFEST_FILES = (
    "package.json",
    "tsconfig.json",
    "next.config.js",
    "next.config.mjs",
    "next.config.ts",
    "vite.config.js",
    "vite.config.ts",
    "vite.config.mjs",
    "requirements.txt",
    "pyproject.toml",
    "main.py",
    "app/main.py",
    "src/main.py",
    "index.html",
)


def _is_secret_delivery_filename(name: str) -> bool:
    low = (name or "").lower()
    return (
        low == ".env"
        or low.startswith(".env.")
        or low.endswith(".pem")
        or low.endswith(".key")
        or low.startswith("id_rsa")
    )


def _is_excluded_delivery_path(rel_posix: str) -> bool:
    if not rel_posix or rel_posix.startswith("/"):
        return True
    parts = [p for p in rel_posix.split("/") if p]
    if not parts or any(p == ".." for p in parts):
        return True
    if any(p in _EXCLUDED_DELIVERY_DIRS for p in parts[:-1]):
        return True
    name = parts[-1]
    if name in _EXCLUDED_DELIVERY_DIRS or name in _EXCLUDED_DELIVERY_FILES:
        return True
    if _is_secret_delivery_filename(name):
        return True
    if Path(name).suffix.lower() in _BINARY_DELIVERY_EXTS:
        return True
    return False


def _gather_delivery_candidates(git_meta: dict, base_root: Path) -> list:
    changed = (git_meta or {}).get("changed_files") or {}
    primary = []
    if isinstance(changed, dict):
        primary.extend(changed.get("files_created") or [])
        primary.extend(changed.get("files_patched") or [])
    if primary:
        seen = set()
        out = []
        for raw in primary:
            norm = str(raw or "").replace("\\", "/").strip()
            if norm.startswith("./"):
                norm = norm[2:]
            if norm and norm not in seen:
                seen.add(norm)
                out.append(norm)
        for manifest_rel in _ROOT_MANIFEST_FILES:
            if manifest_rel not in seen and (base_root / manifest_rel).is_file():
                seen.add(manifest_rel)
                out.append(manifest_rel)
        return out

    candidates = []
    for dirpath, dirnames, filenames in os.walk(base_root):
        dirnames[:] = sorted(d for d in dirnames if d not in _EXCLUDED_DELIVERY_DIRS)
        for fname in sorted(filenames):
            full_path = Path(dirpath) / fname
            try:
                rel_posix = full_path.relative_to(base_root).as_posix()
            except ValueError:
                continue
            candidates.append(rel_posix)
    return candidates


def collect_delivery_source_files(
    git_meta: dict,
    root_dir: Optional[Path] = None,
    max_files: int = 80,
    max_file_bytes: int = 200_000,
    max_total_bytes: int = 2_000_000,
) -> list:
    """Recolecta archivos fuente entregables para sincronizar a SandboxFile (sin binarios ni secretos)."""
    base_root = Path(root_dir).resolve() if root_dir is not None else Path.cwd().resolve()
    candidates = _gather_delivery_candidates(git_meta, base_root)
    results = []
    total_bytes = 0

    for rel_posix in candidates:
        if _is_excluded_delivery_path(rel_posix):
            continue
        target = (base_root / rel_posix).resolve()
        try:
            target.relative_to(base_root)
        except ValueError:
            continue
        if not target.is_file():
            continue
        try:
            size = target.stat().st_size
        except OSError:
            continue
        if size > max_file_bytes:
            continue
        if len(results) >= max_files:
            print(f"[!] Límite de {max_files} archivos alcanzado al sincronizar código fuente.", file=sys.stderr)
            break
        try:
            raw = target.read_bytes()
        except OSError:
            continue
        if b"\x00" in raw[:4096]:
            continue
        if total_bytes + len(raw) > max_total_bytes:
            print(f"[!] Límite total de {max_total_bytes} bytes alcanzado; se omiten archivos restantes.", file=sys.stderr)
            break
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        results.append({"path": rel_posix, "content": text})
        total_bytes += len(raw)

    return results

def _record_local_session_start(cfg, issue, stages=("DEV",), overwrite=False):
    """Guarda timestamps ISO UTC de inicio por etapa en ma_config.json."""
    try:
        from datetime import datetime, timezone
        now_iso = datetime.now(timezone.utc).isoformat()
        starts = cfg.setdefault("session_starts", {})
        issue_starts = starts.setdefault(issue, {})
        for st in stages:
            if overwrite or st not in issue_starts:
                issue_starts[st] = now_iso
        save_config(cfg)
    except Exception:
        pass


def _compute_local_elapsed_ms(cfg, issue, stage):
    """Calcula duración local en ms desde session_starts[issue][stage] si existe."""
    try:
        from datetime import datetime, timezone
        iso_ts = cfg.get("session_starts", {}).get(issue, {}).get(stage)
        if not iso_ts:
            return None
        started = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        elapsed_ms = int((datetime.now(timezone.utc) - started).total_seconds() * 1000)
        return max(1000, min(elapsed_ms, 86_400_000))
    except Exception:
        return None


def _collect_cli_telemetry(args, cfg, issue, stage, api_url: Optional[str] = None):
    """Recopila telemetría CLI/env/config sin fallar si no hay datos."""
    tel = {}
    model = _resolve_default_model(args, cfg, api_url=api_url)
    if model:
        tel["model_used"] = model
    provider = getattr(args, "provider", None) or os.environ.get("MA_ANTIGRAVITY_PROVIDER")
    if provider:
        tel["provider"] = provider
    duration_ms = getattr(args, "duration_ms", None)
    if duration_ms is not None:
        tel["duration_ms"] = int(duration_ms)
    else:
        elapsed = _compute_local_elapsed_ms(cfg, issue, stage)
        if elapsed is not None:
            tel["client_elapsed_ms"] = elapsed
    tokens_in = getattr(args, "tokens_input", None)
    if tokens_in is not None:
        tel["tokens_input"] = int(tokens_in)
    tokens_out = getattr(args, "tokens_output", None)
    if tokens_out is not None:
        tel["tokens_output"] = int(tokens_out)
    return tel


def _print_telemetry_feedback(res):
    """Imprime resumen de telemetría devuelto por el servidor si está presente."""
    if not isinstance(res, dict):
        return
    tel = res.get("telemetry") or res.get("_telemetry")
    if isinstance(tel, dict) and tel:
        model = tel.get("model_used") or tel.get("model") or "N/A"
        dur = tel.get("duration_ms")
        dur_str = f"{dur}ms" if dur is not None else "N/A"
        print(f"    Telemetría: model={model}, duration={dur_str}")


def _merge_qa_telemetry(report_data, args, cfg, issue, api_url: Optional[str] = None):
    """Fusiona telemetría CLI/timer real en report_data['_metrics'] priorizando cronómetro real."""
    cli_qa_tel = _collect_cli_telemetry(args, cfg, issue, "QA", api_url=api_url)
    if cli_qa_tel and isinstance(report_data, dict):
        metrics = report_data.setdefault("_metrics", {})
        if isinstance(metrics, dict):
            # El cronómetro local real (o --duration-ms explícito) prevalece sobre estimaciones del LLM
            if cli_qa_tel.get("duration_ms") is not None:
                metrics["duration_ms"] = cli_qa_tel["duration_ms"]
            elif cli_qa_tel.get("client_elapsed_ms") is not None:
                if metrics.get("duration_ms") is not None:
                    metrics.setdefault("llm_reported_duration_ms", metrics["duration_ms"])
                metrics["duration_ms"] = cli_qa_tel["client_elapsed_ms"]
                metrics["client_elapsed_ms"] = cli_qa_tel["client_elapsed_ms"]
            for k, v in cli_qa_tel.items():
                if k in ("duration_ms", "client_elapsed_ms"):
                    continue
                if metrics.get(k) is None:
                    metrics[k] = v


def _sync_server_qa_task_to_disk(res, qa_task_path):
    """Sincroniza el 4_QA_TASK.md autoritativo retornado por el servidor tras complete-dev."""
    if not isinstance(res, dict):
        return
    server_qa = res.get("qa_task")
    if isinstance(server_qa, str) and server_qa.strip():
        try:
            qa_task_path.parent.mkdir(parents=True, exist_ok=True)
            qa_task_path.write_text(server_qa, encoding="utf-8")
            print(f"    Sincronizado: {qa_task_path} (QA_TASK oficial del servidor)")
        except Exception:
            pass


def _add_telemetry_args(p):
    """Agrega flags opcionales de telemetría a subcomandos CLI."""
    p.add_argument("--model", help="Modelo IDE usado (override de MA_ANTIGRAVITY_MODEL)")
    p.add_argument("--provider", help="Proveedor LLM (override de MA_ANTIGRAVITY_PROVIDER)")
    p.add_argument("--duration-ms", type=int, help="Duración explícita en milisegundos")
    p.add_argument("--tokens-input", type=int, help="Tokens de entrada consumidos")
    p.add_argument("--tokens-output", type=int, help="Tokens de salida generados")

def _format_memory_chunks_markdown(results):
    blocks = []
    for item in (results or []):
        agente = item.get("agente") or "UNKNOWN"
        section_key = item.get("section_key") or item.get("seccion") or "GENERAL"
        hu_id = item.get("hu_id") or ""
        content = (item.get("content") or "").strip()
        blocks.append(f"[Fuente: {agente} | Sección: {section_key} | HU: {hu_id}]\n{content}")
    return "\n\n---\n\n".join(blocks)


def cmd_memory_handoff(args):
    _, api_url, token, issue = _resolve_auth(args, "issue")
    url = f"{api_url}/api/v1/remote/initiatives/{issue}/memory/handoff"
    res = make_request("GET", url, token)
    if getattr(args, "write", False):
        target_dir = os.path.join(".agentscontext", issue)
        os.makedirs(target_dir, exist_ok=True)
        out_path = os.path.join(target_dir, "handoff.json")
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_memory_search(args):
    _, api_url, token, issue = _resolve_auth(args, "issue")
    payload = {"query": args.query, "top_k": int(args.top_k)}
    if getattr(args, "agente", None):
        payload["agente"] = args.agente
    if getattr(args, "agents", None):
        agentes = [a.strip().upper() for a in str(args.agents).split(",") if a.strip()]
        if agentes:
            payload["agentes_filtro"] = agentes
    if getattr(args, "scope", None):
        payload["scope"] = args.scope
    if getattr(args, "project_history", False):
        payload["include_project_history"] = True
    if getattr(args, "hu", None):
        payload["hu_id"] = args.hu
    url = f"{api_url}/api/v1/remote/initiatives/{issue}/memory/search"
    res = make_request("POST", url, token, payload)
    if getattr(args, "markdown", False):
        md = res.get("formatted_markdown") if isinstance(res, dict) else None
        if md is None and isinstance(res, dict):
            md = _format_memory_chunks_markdown(res.get("results") or [])
        print(md or "")
    else:
        print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_memory_section(args):
    _, api_url, token, issue = _resolve_auth(args, "issue")
    payload = {
        "hu_id": getattr(args, "hu", None) or issue,
        "section_key": args.section_key,
    }
    if getattr(args, "agente", None):
        payload["agente"] = args.agente
    if getattr(args, "scope", None):
        payload["scope"] = args.scope
    url = f"{api_url}/api/v1/remote/initiatives/{issue}/memory/section"
    res = make_request("POST", url, token, payload)
    if getattr(args, "markdown", False) and isinstance(res, dict):
        chunks = res.get("chunks") or []
        parts = [str(c.get("content") or "") for c in chunks if c.get("content") is not None]
        print("\n\n".join(parts))
    else:
        print(json.dumps(res, indent=2, ensure_ascii=False))


def _register_memory_subcommands(subparsers, add_common_fn):
    p_ho = subparsers.add_parser("memory-handoff", help="Consulta el handoff estructurado de la iniciativa")
    add_common_fn(p_ho, with_issue=True)
    p_ho.add_argument("--write", action="store_true", help="Guarda .agentscontext/{issue}/handoff.json localmente")

    p_ms = subparsers.add_parser("memory-search", help="Búsqueda semántica en MemoriaPipeline")
    add_common_fn(p_ms, with_issue=True)
    p_ms.add_argument("--query", required=True, help="Consulta semántica")
    p_ms.add_argument("--top-k", type=int, default=6, help="Número máximo de fragmentos")
    p_ms.add_argument("--agente", default=None, help="Filtrar por rol (PO, UXUI, ARCH, DEV, QA)")
    p_ms.add_argument("--agents", default=None, help="Filtrar por múltiples roles CSV (ej. PO,UXUI)")
    p_ms.add_argument("--scope", default=None, help="Filtrar por scope (ARTIFACT, PROJECT_HISTORY)")
    p_ms.add_argument("--project-history", action="store_true", help="Incluye historial del mismo proyecto")
    p_ms.add_argument("--hu", default=None, help="Override de hu_id")
    p_ms.add_argument("--markdown", action="store_true", help="Imprime formatted_markdown legible")

    p_sec = subparsers.add_parser("memory-section", help="Recupera una sección exacta por section_key")
    add_common_fn(p_sec, with_issue=True)
    p_sec.add_argument("--section-key", required=True, help="Clave canónica de sección")
    p_sec.add_argument("--hu", default=None, help="Override de hu_id")
    p_sec.add_argument("--agente", default=None, help="Filtrar por rol")
    p_sec.add_argument("--scope", default=None, help="Filtrar por scope")
    p_sec.add_argument("--markdown", action="store_true", help="Concatena content de los chunks sin truncar")

    return {
        "memory-handoff": cmd_memory_handoff,
        "memory-search": cmd_memory_search,
        "memory-section": cmd_memory_section,
    }


def cmd_complete_dev(args):
    cfg, api_url, token, issue = _resolve_auth(args, "issue")
    dev_output_path = Path(".agentscontext") / issue / "3_DEV_OUTPUT.md"
    if not dev_output_path.exists():
        dev_output_path = Path(__file__).resolve().parent / issue / "3_DEV_OUTPUT.md"
    if not dev_output_path.exists():
        print(f"[!] No se encontró el archivo de entrega: {dev_output_path}", file=sys.stderr)
        sys.exit(1)
    dev_output = dev_output_path.read_text(encoding="utf-8")
    if not dev_output.strip():
        print(f"[!] El archivo de entrega está vacío: {dev_output_path}", file=sys.stderr)
        sys.exit(1)
    qa_task_path = dev_output_path.parent / "4_QA_TASK.md"
    qa_task = qa_task_path.read_text(encoding="utf-8") if qa_task_path.exists() else None

    base_branch = cfg.get("base_branch") or "main"
    git_meta = collect_git_delivery_metadata(base_branch)
    active_branch = git_meta.get("git_branch") or cfg.get("branch") or ""
    preflight_git_delivery(issue, base_branch, git_meta=git_meta, auto_push=bool(getattr(args, "push", True)), allow_dirty=bool(getattr(args, "allow_dirty", False)))

    payload = {
        "dev_output": dev_output, "qa_task": qa_task,
        "notes": f"Entregado vía CLI Bridge desde rama {active_branch or 'local'}",
        "git_branch": git_meta.get("git_branch"), "base_branch": git_meta.get("base_branch"),
        "base_sha": git_meta.get("base_sha"), "head_sha": git_meta.get("head_sha"), "changed_files": git_meta.get("changed_files"),
    }
    if getattr(args, "draft", False):
        payload["draft"] = True
    is_brownfield = str(cfg.get("project_mode") or "").upper() == "BROWNFIELD"
    if not getattr(args, "no_upload_files", False) and not is_brownfield:
        delivery_files = collect_delivery_source_files(git_meta)
        if delivery_files:
            payload["files"] = delivery_files
            print(f"[*] Sincronizando {len(delivery_files)} archivo(s) fuente hacia SandboxFile...")
    cli_dev_tel = _collect_cli_telemetry(args, cfg, issue, "DEV", api_url=api_url)
    if cli_dev_tel:
        payload.update(cli_dev_tel)

    url = f"{api_url}/api/v1/remote/initiatives/{issue}/complete-dev"
    print(f"[*] Enviando entrega de desarrollo para {issue} hacia {url}...")
    res = make_request("POST", url, token, payload)
    _record_local_session_start(cfg, issue, ("QA",), overwrite=True)
    print(f"[+] Desarrollo registrado exitosamente:\n    Estado: {res.get('current_state')}\n    Responsable: {res.get('active_owner')}")
    _print_pr_feedback(res); _print_telemetry_feedback(res); _sync_server_qa_task_to_disk(res, qa_task_path)


def cmd_submit_qa(args):
    cfg, api_url, token, issue = _resolve_auth(args, "issue")
    qa_report_path = Path(".agentscontext") / issue / "4_QA_REPORT.json"
    if not qa_report_path.exists():
        qa_report_path = Path(__file__).resolve().parent / issue / "4_QA_REPORT.json"
    if not qa_report_path.exists():
        print(f"[!] No se encontró el reporte QA: {qa_report_path}", file=sys.stderr)
        sys.exit(1)
    try:
        report_data = json.loads(qa_report_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[!] Error leyendo JSON de {qa_report_path}: {e}", file=sys.stderr)
        sys.exit(1)
    if isinstance(report_data, dict):
        base_branch = cfg.get("base_branch") or "main"
        git_meta = collect_git_delivery_metadata(base_branch)
        preflight_git_delivery(issue, base_branch, git_meta=git_meta, auto_push=bool(getattr(args, "push", True)), allow_dirty=bool(getattr(args, "allow_dirty", False)))
        report_data["_git_meta"] = {"git_branch": git_meta.get("git_branch"), "base_branch": git_meta.get("base_branch"), "base_sha": git_meta.get("base_sha"), "head_sha": git_meta.get("head_sha")}
        _merge_qa_telemetry(report_data, args, cfg, issue, api_url=api_url)
    url = f"{api_url}/api/v1/remote/initiatives/{issue}/submit-qa"
    print(f"[*] Enviando reporte de QA para {issue} hacia {url}...")
    res = make_request("POST", url, token, report_data)
    print(f"[+] QA procesado exitosamente:\n    Estado: {res.get('current_state')}\n    QA Status: {res.get('qa_status')}")
    _print_pr_feedback(res); _print_telemetry_feedback(res)


def cmd_inject_lesson(args):
    _, api_url, token, project = _resolve_auth(args, "project")
    payload = {"lesson": args.lesson, "key": args.key or "tech_configs", "target": args.target or "project", "reason": args.reason or "Lección agregada vía CLI Bridge"}
    url = f"{api_url}/api/v1/remote/projects/{project}/lessons"
    print(f"[*] Inyectando lección aprendida en {project}...")
    res = make_request("POST", url, token, payload)
    print(f"[+] Lección inyectada con éxito: {res.get('message', 'OK')}")
    local_ctx = Path("PROJECT_CONTEXT.md")
    if not local_ctx.exists():
        local_ctx = Path(__file__).resolve().parent.parent / "PROJECT_CONTEXT.md"
    if local_ctx.exists():
        try:
            curr = local_ctx.read_text(encoding="utf-8")
            if args.lesson not in curr:
                local_ctx.write_text(curr.rstrip() + f"\n\n### Lecciones Aprendidas Recientes\n- [Lección {project}]: {args.lesson}\n", encoding="utf-8")
                print("    Actualizado localmente ./PROJECT_CONTEXT.md")
        except Exception:
            pass


def cmd_pull_context(args):
    _ensure_local_git_exclude()
    cfg, api_url, token, issue = _resolve_auth(args, "issue")
    _auto_sync_workspace_for_issue(cfg.get("base_branch") or "main", issue, sync_branch=not bool(getattr(args, "no_sync", False)))
    url = f"{api_url}/api/v1/remote/initiatives/{issue}/context-pack"
    print(f"[*] Obteniendo paquete de contexto actualizado para {issue}...")
    res = make_request("GET", url, token)
    files = res.get("files", {})
    for rel_path, content in files.items():
        dest = Path(rel_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        print(f"    Actualizado: {rel_path}")
    print(f"[+] {len(files)} archivos sincronizados exitosamente.")
    _record_local_session_start(cfg, issue, ("DEV", "QA") if any(str(p).endswith("4_QA_TASK.md") for p in files) else ("DEV",))


def main():
    parser = argparse.ArgumentParser(description="MultiAgente Factory CLI Bridge")
    subparsers = parser.add_subparsers(dest="command", required=True)

    def _add_common(p, with_issue=True):
        p.add_argument("--api-url", help="Override de URL de API")
        p.add_argument("--token", help="Override de token")
        if with_issue:
            p.add_argument("--issue", help="Override de clave de iniciativa")

    p_login = subparsers.add_parser("login", help="Autentica este equipo y guarda credenciales globales")
    _add_common(p_login, with_issue=True)
    p_login.add_argument("--frontend-url", help="Override de URL del frontend para login 1-clic")
    p_login.add_argument("--no-browser", action="store_true", help="Autenticación interactiva por terminal sin navegador")
    p_login.add_argument("--days", type=int, default=None, help="Duración del token en días (0 = sin expiración)")
    p_login.add_argument("--device", help="Nombre del dispositivo"); p_login.add_argument("--project", help="Código del proyecto")
    p_login.add_argument("--model", help="Modelo IDE por defecto")

    p_whoami = subparsers.add_parser("whoami", help="Muestra la identidad CLI autenticada y estado del token")
    _add_common(p_whoami, with_issue=False)

    p_dev = subparsers.add_parser("complete-dev", help="Envía entrega de desarrollo")
    _add_common(p_dev, with_issue=True); _add_git_delivery_args(p_dev, with_draft=True); _add_telemetry_args(p_dev)
    p_dev.add_argument("--no-upload-files", action="store_true", default=False, help="Omitir subida de archivos fuente en complete-dev")

    p_qa = subparsers.add_parser("submit-qa", help="Envía reporte de QA")
    _add_common(p_qa, with_issue=True); _add_git_delivery_args(p_qa, with_draft=False); _add_telemetry_args(p_qa)

    p_lesson = subparsers.add_parser("inject-lesson", help="Registra lección aprendida")
    _add_common(p_lesson, with_issue=False)
    p_lesson.add_argument("--lesson", required=True, help="Texto de la lección aprendida")
    p_lesson.add_argument("--key", default="tech_configs", help="Sección destino en PROJECT_CONTEXT.md")
    p_lesson.add_argument("--target", default="project", choices=["project", "profile"], help="Ámbito de la lección")
    p_lesson.add_argument("--reason", default="", help="Motivo de la lección"); p_lesson.add_argument("--project", help="Override de código de proyecto")

    p_pull = subparsers.add_parser("pull-context", help="Descarga contexto actualizado y sincroniza rama Git")
    _add_common(p_pull, with_issue=True); p_pull.add_argument("--no-sync", action="store_true", default=False, help="Omitir auto-sync de rama Git local")

    dispatch = {"login": cmd_login, "whoami": cmd_whoami, "complete-dev": cmd_complete_dev, "submit-qa": cmd_submit_qa, "inject-lesson": cmd_inject_lesson, "pull-context": cmd_pull_context}
    dispatch.update(_register_memory_subcommands(subparsers, _add_common))
    args = parser.parse_args()
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
