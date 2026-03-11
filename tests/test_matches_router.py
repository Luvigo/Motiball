"""
Tests básicos para el router de partidos.
"""
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)


def test_get_upcoming_matches_mocked():
    """
    Prueba el endpoint /matches/upcoming con un mock de la API.
    
    NOTA: Este test usa un mock para no depender de la API externa.
    En el futuro, se pueden crear fixtures más robustas o usar
    herramientas como pytest-mock para una mejor gestión de mocks.
    """
    # Mock de la respuesta de la API
    mock_api_response = {
        "response": [
            {
                "fixture": {
                    "id": 12345,
                    "date": "2024-03-15T15:00:00Z"
                },
                "league": {
                    "id": 39,
                    "name": "Premier League"
                },
                "teams": {
                    "home": {
                        "id": 50,
                        "name": "Manchester City"
                    },
                    "away": {
                        "id": 49,
                        "name": "Chelsea"
                    }
                },
                "venue": {
                    "name": "Etihad Stadium"
                }
            }
        ]
    }
    
    # Mock del método get_upcoming_matches del cliente
    with patch("app.routers.matches.get_football_api_client") as mock_client:
        mock_api_client = MagicMock()
        mock_api_client.get_upcoming_matches.return_value = mock_api_response
        mock_client.return_value = mock_api_client
        
        # Hacer la petición
        response = client.get("/matches/upcoming?league_id=39&date=2024-03-15")
        
        # Verificar respuesta
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            assert "match_id" in data[0]
            assert "league_id" in data[0]
            assert "home_team_name" in data[0]


def test_get_upcoming_matches_invalid_params():
    """
    Prueba que el endpoint valida correctamente los parámetros requeridos.
    """
    # Sin parámetros
    response = client.get("/matches/upcoming")
    assert response.status_code == 422  # Unprocessable Entity
    
    # Solo con league_id
    response = client.get("/matches/upcoming?league_id=39")
    assert response.status_code == 422

