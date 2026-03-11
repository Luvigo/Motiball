"""
Tests básicos para el router de predicciones.
"""
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)


def test_predict_match_mocked():
    """
    Prueba el endpoint POST /predictions/predict con mocks de la API.
    
    Este test mockea todas las llamadas a la API para no depender de
    servicios externos y verificar que la lógica de predicción funciona correctamente.
    """
    # Mock de estadísticas del equipo local
    mock_home_stats = {
        "response": {
            "team": {
                "id": 1,
                "name": "Team A"
            },
            "league": {
                "id": 10,
                "season": 2024
            },
            "fixtures": {
                "played": {"total": 30},
                "wins": {"total": 18},
                "draws": {"total": 7},
                "loses": {"total": 5}
            },
            "goals": {
                "for": {
                    "total": {"total": 60}
                },
                "against": {
                    "total": {"total": 30}
                }
            }
        }
    }
    
    # Mock de estadísticas del equipo visitante
    mock_away_stats = {
        "response": {
            "team": {
                "id": 2,
                "name": "Team B"
            },
            "league": {
                "id": 10,
                "season": 2024
            },
            "fixtures": {
                "played": {"total": 30},
                "wins": {"total": 15},
                "draws": {"total": 8},
                "loses": {"total": 7}
            },
            "goals": {
                "for": {
                    "total": {"total": 50}
                },
                "against": {
                    "total": {"total": 35}
                }
            }
        }
    }
    
    # Mock de head-to-head
    mock_h2h = {
        "response": [
            {
                "fixture": {"id": 1},
                "teams": {
                    "home": {"id": 1, "name": "Team A"},
                    "away": {"id": 2, "name": "Team B"}
                },
                "score": {
                    "fulltime": {"home": 2, "away": 1}
                }
            },
            {
                "fixture": {"id": 2},
                "teams": {
                    "home": {"id": 1, "name": "Team A"},
                    "away": {"id": 2, "name": "Team B"}
                },
                "score": {
                    "fulltime": {"home": 1, "away": 1}
                }
            }
        ]
    }
    
    # Mock del cliente de API
    with patch("app.routers.predictions.get_football_api_client") as mock_client:
        mock_api_client = MagicMock()
        mock_api_client.get_team_stats.side_effect = [mock_home_stats, mock_away_stats]
        mock_api_client.get_head_to_head.return_value = mock_h2h
        mock_client.return_value = mock_api_client
        
        # Mock del caché (siempre vacío para forzar llamadas a la API)
        with patch("app.routers.predictions.get_cache") as mock_cache:
            mock_cache_instance = MagicMock()
            mock_cache_instance.get.return_value = None  # Caché vacío
            mock_cache.return_value = mock_cache_instance
            
            # Hacer la petición
            request_body = {
                "home_team_id": 1,
                "away_team_id": 2,
                "league_id": 10,
                "season": 2024,
                "match_date": "2024-12-01T20:00:00Z"
            }
            
            response = client.post("/predictions/predict", json=request_body)
            
            # Verificar respuesta
            assert response.status_code == 200
            data = response.json()
            
            # Verificar que tiene las probabilidades
            assert "home_win_probability" in data
            assert "draw_probability" in data
            assert "away_win_probability" in data
            
            # Verificar que las probabilidades están en el rango [0, 1]
            assert 0.0 <= data["home_win_probability"] <= 1.0
            assert 0.0 <= data["draw_probability"] <= 1.0
            assert 0.0 <= data["away_win_probability"] <= 1.0
            
            # Verificar que la suma de probabilidades es aproximadamente 1.0
            total_prob = (
                data["home_win_probability"] +
                data["draw_probability"] +
                data["away_win_probability"]
            )
            assert abs(total_prob - 1.0) < 0.01, f"Las probabilidades deben sumar 1.0, pero suman {total_prob}"
            
            # Verificar que recommended_outcome es válido
            assert data["recommended_outcome"] in ["HOME", "DRAW", "AWAY"]
            
            # Verificar que hay una explicación
            assert "explanation" in data
            assert len(data["explanation"]) > 0
            
            # Verificar que incluye los IDs del partido
            assert data["home_team_id"] == 1
            assert data["away_team_id"] == 2
            assert data["league_id"] == 10
            assert data["season"] == 2024


def test_predict_match_invalid_request():
    """
    Prueba que el endpoint valida correctamente los parámetros requeridos.
    """
    # Request sin campos requeridos
    response = client.post("/predictions/predict", json={})
    assert response.status_code == 422  # Unprocessable Entity
    
    # Request con campos inválidos
    invalid_request = {
        "home_team_id": "invalid",  # Debe ser int
        "away_team_id": 2,
        "league_id": 10,
        "season": 2024,
        "match_date": "2024-12-01T20:00:00Z"
    }
    response = client.post("/predictions/predict", json=invalid_request)
    assert response.status_code == 422

