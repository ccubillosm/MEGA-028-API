from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_app_boot_and_openapi_smoke():
    """Prueba de humo agnóstica de rutas para verificar arranque de FastAPI y esquema OpenAPI."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert isinstance(schema.get("paths"), dict) and len(schema["paths"]) > 0
    if "/health" in schema["paths"]:
        health_resp = client.get("/health")
        assert health_resp.status_code == 200
