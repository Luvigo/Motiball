"""
Tests para el parser robusto de estadísticas.
"""
from app.utils.stats_parser import (
    parse_team_stats_from_api_response,
    parse_stats_from_fixtures,
    TeamStatsParsed
)


def test_parse_team_stats_with_valid_data():
    """Test que el parser extrae correctamente datos válidos."""
    api_response = {
        "response": {
            "team": {"id": 65, "name": "Manchester City"},
            "fixtures": {
                "played": {"total": 20},
                "wins": {"total": 14},
                "draws": {"total": 4},
                "loses": {"total": 2}
            },
            "goals": {
                "for": {"total": {"total": 45}},
                "against": {"total": {"total": 20}}
            }
        }
    }
    
    stats = parse_team_stats_from_api_response(api_response, 65, 39, 2024)
    
    assert stats.matches_played == 20
    assert stats.wins == 14
    assert stats.draws == 4
    assert stats.losses == 2
    assert stats.goals_for == 45
    assert stats.goals_against == 20
    assert stats.goals_for_per_match == 2.25
    assert stats.goals_against_per_match == 1.0
    assert stats.win_rate == 0.7
    assert stats.data_source == "team_stats_endpoint"


def test_parse_team_stats_with_football_data_org_format():
    """Test que el parser maneja el formato de Football-Data.org."""
    api_response = {
        "response": {
            "team": {"id": 65, "name": "Manchester City"},
            "fixtures": {
                "played": {"total": 23},
                "wins": {"total": 14},
                "draws": {"total": 5},
                "loses": {"total": 4}
            },
            "goals": {
                "for": {"total": {"total": 47}},
                "against": {"total": {"total": 25}}
            }
        }
    }
    
    stats = parse_team_stats_from_api_response(api_response, 65, 39, 2024)
    
    assert stats.matches_played == 23
    assert stats.wins == 14
    assert stats.goals_for == 47
    assert abs(stats.win_rate - (14/23)) < 0.001


def test_parse_stats_from_fixtures():
    """Test que el parser calcula stats desde fixtures."""
    fixtures_response = {
        "response": [
            {
                "fixture": {"id": 1},
                "teams": {
                    "home": {"id": 65, "name": "Man City"},
                    "away": {"id": 66, "name": "Man United"}
                },
                "score": {
                    "fulltime": {"home": 2, "away": 1}
                }
            },
            {
                "fixture": {"id": 2},
                "teams": {
                    "home": {"id": 70, "name": "Arsenal"},
                    "away": {"id": 65, "name": "Man City"}
                },
                "score": {
                    "fulltime": {"home": 1, "away": 1}
                }
            }
        ]
    }
    
    stats = parse_stats_from_fixtures(fixtures_response, 65, 39, 2024)
    
    assert stats.matches_played == 2
    assert stats.wins == 1  # Ganó el primer partido
    assert stats.draws == 1  # Empató el segundo
    assert stats.losses == 0
    assert stats.goals_for == 3  # 2 + 1
    assert stats.goals_against == 2  # 1 + 1
    assert stats.data_source == "fixtures-derived"


def test_parse_stats_handles_empty_data():
    """Test que el parser maneja datos vacíos correctamente."""
    api_response = {
        "response": {
            "team": {"id": 65},
            "fixtures": {},
            "goals": {}
        }
    }
    
    stats = parse_team_stats_from_api_response(api_response, 65, 39, 2024)
    
    assert stats.matches_played == 0
    assert stats.wins == 0
    assert stats.goals_for == 0
    assert stats.win_rate == 0.0


def test_parse_stats_handles_missing_keys():
    """Test que el parser maneja claves faltantes."""
    api_response = {
        "response": {}
    }
    
    stats = parse_team_stats_from_api_response(api_response, 65, 39, 2024)
    
    assert stats.matches_played == 0
    assert stats.win_rate == 0.0
