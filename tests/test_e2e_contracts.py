"""E2E contract integrity and OpenAPI conformance tests for MEGA-028-INT-001."""

from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
CONTRACTS_DIR = ROOT_DIR / "contracts"

EXPECTED_SHA256 = {
    "auth_openapi.json": "e80ded92ef5dd909f1c8b99ce9f651b656d64b481dd2986b014f0ad443aabe85",
    "invoices_openapi.json": "092e1fb71b802978cf53af8dad4f54e732c592641010dbf2459ad26e3f404ae0",
    "support_openapi.json": "3cf75d90cbeacbd5681f848d90a2a438f83e9e8a1e9b3ec076f08cd2adb6d6fb",
}


def _http_get_json(url: str) -> tuple[int, dict[str, Any]]:
    req = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="ignore")
        return exc.code, json.loads(raw) if raw else {}


@pytest.mark.e2e
@pytest.mark.parametrize("filename,expected_hash", sorted(EXPECTED_SHA256.items()))
def test_contract_sha256_integrity(filename: str, expected_hash: str) -> None:
    """BR-01: Los contratos OpenAPI montados no deben sufrir alteraciones."""
    contract_path = CONTRACTS_DIR / filename
    assert contract_path.is_file(), f"Contrato faltante: {contract_path}"
    actual_hash = hashlib.sha256(contract_path.read_bytes()).hexdigest()
    assert actual_hash == expected_hash, (
        f"Hash SHA-256 inválido para {filename}: esperado {expected_hash}, obtenido {actual_hash}"
    )


@pytest.mark.e2e
@pytest.mark.parametrize(
    "filename,expected_paths",
    [
        (
            "auth_openapi.json",
            {
                "/api/auth/login": {"post"},
                "/api/auth/refresh": {"post"},
                "/api/auth/me": {"get"},
                "/api/auth/soporte/check": {"get"},
            },
        ),
        (
            "invoices_openapi.json",
            {
                "/api/invoices": {"get"},
                "/api/invoices/{id}": {"get"},
                "/api/invoices/{id}/receipt": {"get"},
            },
        ),
        (
            "support_openapi.json",
            {
                "/api/support/tickets": {"post", "get"},
                "/api/support/tickets/{id}": {"get", "patch"},
            },
        ),
    ],
)
def test_contract_openapi_structure(
    filename: str, expected_paths: dict[str, set[str]]
) -> None:
    """Valida que cada contrato declare paths, métodos HTTP y BearerAuth."""
    spec = json.loads((CONTRACTS_DIR / filename).read_text(encoding="utf-8"))
    assert str(spec.get("openapi", "")).startswith("3.0.")
    schemes = spec.get("components", {}).get("securitySchemes", {})
    assert "BearerAuth" in schemes, f"BearerAuth ausente en {filename}"
    assert schemes["BearerAuth"].get("scheme") == "bearer"

    paths = spec.get("paths", {})
    for route, methods in expected_paths.items():
        assert route in paths, f"Ruta {route} ausente en {filename}"
        actual_methods = {m.lower() for m in paths[route].keys()}
        assert methods.issubset(actual_methods), (
            f"Métodos faltantes en {filename} {route}: esperado {methods}, actual {actual_methods}"
        )


@pytest.mark.e2e
def test_backend_openapi_exposes_all_contract_paths(backend_server: str) -> None:
    """Shift-Left Contract Conformance: el backend federado debe exponer todos los contratos."""
    status, live_spec = _http_get_json(f"{backend_server}/openapi.json")
    assert status == 200, f"No se pudo obtener /openapi.json (status={status})"
    live_paths = live_spec.get("paths", {})

    missing: list[str] = []
    for filename in sorted(EXPECTED_SHA256.keys()):
        contract = json.loads((CONTRACTS_DIR / filename).read_text(encoding="utf-8"))
        for route, operations in contract.get("paths", {}).items():
            live_ops = {m.lower() for m in live_paths.get(route, {}).keys()}
            for method in operations.keys():
                if method.lower() not in live_ops:
                    missing.append(f"{method.upper()} {route} ({filename})")

    assert not missing, (
        "El backend federado no expone operaciones declaradas en los contratos: "
        + ", ".join(missing)
    )
