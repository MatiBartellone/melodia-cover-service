"""
Test básico para verificar que la aplicación se inicia correctamente.
"""
import pytest
from fastapi.testclient import TestClient


def test_app_initialization(client):
    """
    Verifica que la aplicación FastAPI se inicializa correctamente.
    """
    assert client is not None


def test_health_check_endpoint_not_found(client):
    """
    Test temporal - verifica que el endpoint raíz devuelve 404
    (hasta que se implementen los routers).
    """
    response = client.get("/")
    # Por ahora esperamos 404 porque no hay routers configurados
    assert response.status_code == 404
