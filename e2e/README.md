# MEGA-028-INT-001 — Suite E2E y Certificación del Portal Web

## Equivalencia de Artefactos

El arnés de integración del sandbox ejecuta Pytest mediante `tests/conftest.py` (con puertos efímeros dinámicos para `backend_server` y `frontend_server`). La cobertura solicitada en el requerimiento se implementa en:

| Artefacto Referenciado | Implementación Activa en el Repositorio |
| --- | --- |
| `e2e/tests/portal.spec.ts` | `tests/test_e2e_contracts.py`, `tests/test_e2e_auth_invoices.py`, `tests/test_e2e_support_portal.py` |
| `e2e/fixtures/seed_data.py` | Datos seed en `services/backend/backend/auth/service.py` y `services/backend/app/services/mega_028_api_002.py` |
| `e2e/docker-compose.yml` | Orquestación dinámica vía fixtures `backend_server` y `frontend_server` en `tests/conftest.py` |

## Ejecución de Pruebas E2E

```bash
# Desde MEGA-028-INT-001/ con un entorno Python que incluya pytest, fastapi, uvicorn, pydantic, bcrypt y PyJWT
E2E_BACKEND_PYTHON=/ruta/a/python pytest -v
```

## Contratos Verificados (Solo Lectura / SHA-256)

- `contracts/auth_openapi.json` (`OPENAPI_3_1` v1.0.0)
- `contracts/invoices_openapi.json` (`OPENAPI_3_1` v1.0.0)
- `contracts/support_openapi.json` (`OPENAPI_3_1` v1.0.0)
