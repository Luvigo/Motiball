"""
Adaptador para convertir respuestas de diferentes APIs a un formato común.

Este módulo permite que los routers funcionen con múltiples proveedores de API
convirtiendo sus respuestas a un formato estándar.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime


def adapt_football_data_org_matches(api_response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Adapta la respuesta de Football-Data.org a formato compatible con API-Football.
    
    Args:
        api_response: Respuesta de Football-Data.org
        
    Returns:
        Dict en formato compatible con el código existente
    """
    matches = api_response.get("matches", [])
    
    adapted_matches = []
    for match in matches:
        home_team = match.get("homeTeam", {})
        away_team = match.get("awayTeam", {})
        competition = match.get("competition", {})
        
        # Adaptar a formato API-Football
        adapted_match = {
            "fixture": {
                "id": match.get("id"),
                "date": match.get("utcDate"),
                "status": {
                    "short": match.get("status", "NS")
                }
            },
            "league": {
                "id": competition.get("id"),
                "name": competition.get("name"),
                "country": competition.get("area", {}).get("name", "")
            },
            "teams": {
                "home": {
                    "id": home_team.get("id"),
                    "name": home_team.get("name"),
                    "logo": home_team.get("crest", "")
                },
                "away": {
                    "id": away_team.get("id"),
                    "name": away_team.get("name"),
                    "logo": away_team.get("crest", "")
                }
            },
            "score": {
                "fulltime": {
                    "home": match.get("score", {}).get("fullTime", {}).get("home"),
                    "away": match.get("score", {}).get("fullTime", {}).get("away")
                }
            },
            "venue": {
                "name": None  # Football-Data.org no siempre incluye esto
            }
        }
        adapted_matches.append(adapted_match)
    
    return {"response": adapted_matches}


def adapt_football_data_org_team_stats(api_response: Dict[str, Any], season: int) -> Dict[str, Any]:
    """
    Adapta estadísticas de equipo de Football-Data.org.
    
    Nota: Football-Data.org no tiene estadísticas detalladas como API-Football.
    Esta función crea una estructura básica compatible.
    
    Args:
        api_response: Respuesta de Football-Data.org
        season: Año de la temporada
        
    Returns:
        Dict en formato compatible
    """
    # Football-Data.org no tiene endpoint de estadísticas detalladas
    # Retornamos estructura básica
    return {
        "response": {
            "team": {
                "id": api_response.get("id"),
                "name": api_response.get("name")
            },
            "league": {
                "id": None,
                "season": season
            },
            "fixtures": {
                "played": {"total": 0},
                "wins": {"total": 0},
                "draws": {"total": 0},
                "loses": {"total": 0}
            },
            "goals": {
                "for": {"total": {"total": 0}},
                "against": {"total": {"total": 0}}
            }
        }
    }


def get_league_code_from_id(league_id: int) -> Optional[str]:
    """
    Convierte ID de liga de API-Football a código de Football-Data.org.
    
    Args:
        league_id: ID de liga de API-Football o Football-Data.org
        
    Returns:
        Código de liga de Football-Data.org o None
    """
    league_map = {
        # IDs de API-Football (RapidAPI)
        39: "PL",   # Premier League
        140: "PD",  # La Liga
        78: "BL1",  # Bundesliga
        135: "SA",  # Serie A
        61: "FL1",  # Ligue 1
        2: "CL",    # UEFA Champions League
        3: "EL",    # UEFA Europa League
        848: "CLI", # Copa Libertadores
        40: "ELC",  # Championship
        88: "DED",  # Eredivisie
        94: "PPL",  # Primeira Liga
        # IDs de Football-Data.org (pueden ser diferentes)
        2001: "CL",    # UEFA Champions League (ID interno de Football-Data.org)
        2000: "EL",    # UEFA Europa League (ID interno de Football-Data.org)
        2013: "CLI",   # Copa Libertadores (ID interno de Football-Data.org)
        2021: "PL",    # Premier League (ID interno de Football-Data.org)
        2014: "PD",    # La Liga (ID interno de Football-Data.org)
        2002: "BL1",   # Bundesliga (ID interno de Football-Data.org)
        2019: "SA",    # Serie A (ID interno de Football-Data.org)
        2015: "FL1",   # Ligue 1 (ID interno de Football-Data.org)
        2016: "ELC",   # Championship (ID interno de Football-Data.org)
        2003: "DED",   # Eredivisie (ID interno de Football-Data.org)
        2017: "PPL",   # Primeira Liga (ID interno de Football-Data.org)
    }
    return league_map.get(league_id)


def adapt_football_data_org_team_fixtures(api_response: Dict[str, Any], team_id: int) -> Dict[str, Any]:
    """
    Adapta fixtures de equipo de Football-Data.org.
    
    Args:
        api_response: Respuesta de Football-Data.org
        team_id: ID del equipo
        
    Returns:
        Dict en formato compatible
    """
    matches = api_response.get("matches", [])
    
    adapted_matches = []
    for match in matches:
        home_team = match.get("homeTeam", {})
        away_team = match.get("awayTeam", {})
        competition = match.get("competition", {})
        
        adapted_match = {
            "fixture": {
                "id": match.get("id"),
                "date": match.get("utcDate")
            },
            "league": {
                "id": competition.get("id"),
                "name": competition.get("name")
            },
            "teams": {
                "home": {
                    "id": home_team.get("id"),
                    "name": home_team.get("name")
                },
                "away": {
                    "id": away_team.get("id"),
                    "name": away_team.get("name")
                }
            }
        }
        adapted_matches.append(adapted_match)
    
    return {"response": adapted_matches}

