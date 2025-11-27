import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    """
    Fixture que proporciona un cliente de prueba para la aplicación.
    """
    return TestClient(app)

@pytest.fixture
def mock_db_session():
    """
    Fixture que proporciona una sesión de base de datos mock para pruebas.
    """
    # Aquí se configurará una base de datos de prueba
    pass
