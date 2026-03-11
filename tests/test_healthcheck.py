"""
Tests básicos para el endpoint de healthcheck.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    """
    Prueba que el endpoint /health devuelve status 200 y el JSON correcto.
    """
    response = client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "ok"
    assert "app" in data
    assert "version" in data

