import pytest
import threading
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler


class SandboxHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        sandbox_dir = Path(__file__).parent.parent
        super().__init__(*args, directory=str(sandbox_dir), **kwargs)

    def log_message(self, format, *args):
        pass  # Silencia peticiones HTTP para mantener limpia la consola de pytest


@pytest.fixture(scope="session")
def sandbox_url():
    """
    Levanta un servidor HTTP local en un puerto efímero (0)
    durante la ejecución de las pruebas de Playwright.
    """
    server = HTTPServer(("127.0.0.1", 0), SandboxHandler)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{port}/index.html"
    server.shutdown()
