def test_sandbox_smoke(page, sandbox_url):
    """Prueba de humo genérica: verifica carga HTTP 200 y título válido."""
    response = page.goto(sandbox_url)
    assert response is None or response.status == 200
    assert page.title().strip() != ""
