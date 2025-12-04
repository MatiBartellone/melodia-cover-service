import os

# Configurar variables de entorno antes de importar la app
os.environ["AUTH_SERVICE_USERNAME"] = "test_user"
os.environ["AUTH_SERVICE_PASSWORD"] = "test_password"
os.environ["R2_ACCOUNT_ID"] = "test_account_id"
os.environ["R2_ACCESS_KEY_ID"] = "test_access_key"
os.environ["R2_SECRET_ACCESS_KEY"] = "test_secret_key"
os.environ["R2_ENDPOINT"] = "https://test.r2.cloudflarestorage.com"
os.environ["R2_PUBLIC_URL"] = "https://test.r2.dev"

import pytest

@pytest.fixture
def client():
    """
    Fixture que proporciona un cliente de prueba para la aplicación.
    Importa la app solo cuando se necesita para evitar cargar hydra/fairseq.
    """
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)

@pytest.fixture
def mock_db_session():
    """
    Fixture que proporciona una sesión de base de datos mock para pruebas.
    """
    # Aquí se configurará una base de datos de prueba
    pass
