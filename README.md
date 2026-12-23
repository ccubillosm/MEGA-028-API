# MEGA-028-API

- **Épica:** `MEGA-028`
- **Iniciativas consolidadas:** `MEGA-028-API-002`
- **Contratos en `contracts/`:** `auth_openapi.json`, `invoices_openapi.json`, `support_openapi.json`

## Requisitos Previos
- Python 3.10+

## Instalación
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Variables de Entorno
- `JWT_SECRET_KEY`
- `BCRYPT_ROUNDS`

## Ejecución Local
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- Documentación OpenAPI (Swagger): `http://127.0.0.1:8000/docs`
- Si el puerto `8000` está ocupado, usa `--port 8001`.

## Pruebas
```bash
pytest -v
```
