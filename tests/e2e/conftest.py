"""Servidor real de la aplicación para las pruebas E2E.

Arranca la app en un hilo, en un puerto libre, y se lo da a Playwright como `base_url`.
"""

import threading

import pytest
from werkzeug.serving import make_server

from calidad_suelo.web import crear_app, entrenar_componentes


@pytest.fixture(scope="session")
def url_servidor():
    """Levanta el servidor una vez por sesión y lo apaga al terminar."""
    app = crear_app(entrenar_componentes(n_registros=800))
    servidor = make_server("127.0.0.1", 0, app)  # puerto 0 = que el sistema elija uno libre
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    yield f"http://127.0.0.1:{servidor.server_port}"
    servidor.shutdown()


@pytest.fixture(scope="session")
def base_url(url_servidor):
    """pytest-playwright usa esta fixture para resolver page.goto('/')."""
    return url_servidor
