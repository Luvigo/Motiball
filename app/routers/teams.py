"""
Router para endpoints relacionados con equipos.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List

from app.dependencies import get_football_api_client, get_cache
from app.services.football_api_client import FootballAPIClient, FootballAPIError
from app.services.football_data_org_client import FootballDataOrgClient
from app.services.cache import InMemoryCache
from app.models.dto import TeamStatsDTO, TeamFixtureDTO
from app.utils.api_adapter import get_league_code_from_id, adapt_football_data_org_team_fixtures
from app.config import settings

router = APIRouter(prefix="/teams", tags=["teams"])


def _parse_team_stats_from_api(api_response: dict) -> TeamStatsDTO:
    """
    Transforma la respuesta de la API a un TeamStatsDTO.
    
    Args:
        api_response: Respuesta JSON de la API
        
    Returns:
        TeamStatsDTO con las estadísticas del equipo
    """
    response_data = api_response.get("response", {})
    
    team_data = response_data.get("team", {})
    league_data = response_data.get("league", {})
    fixtures_data = response_data.get("fixtures", {})
    goals_data = response_data.get("goals", {})
    
    return TeamStatsDTO(
        team_id=team_data.get("id"),
        team_name=team_data.get("name", ""),
        season=league_data.get("season", 0),
        matches_played=fixtures_data.get("played", {}).get("total", 0),
        wins=fixtures_data.get("wins", {}).get("total", 0),
        draws=fixtures_data.get("draws", {}).get("total", 0),
        losses=fixtures_data.get("loses", {}).get("total", 0),
        goals_for=goals_data.get("for", {}).get("total", {}).get("total", 0),
        goals_against=goals_data.get("against", {}).get("total", {}).get("total", 0),
        goals_difference=(
            goals_data.get("for", {}).get("total", {}).get("total", 0) -
            goals_data.get("against", {}).get("total", {}).get("total", 0)
        ),
        points=league_data.get("standings", [{}])[0].get("points") if league_data.get("standings") else None
    )


def _parse_team_fixtures_from_api(
    api_response: dict,
    team_id: int
) -> List[TeamFixtureDTO]:
    """
    Transforma la respuesta de la API a una lista de TeamFixtureDTO.
    
    Args:
        api_response: Respuesta JSON de la API
        team_id: ID del equipo
        
    Returns:
        Lista de fixtures del equipo
    """
    from datetime import datetime
    
    fixtures = []
    fixtures_data = api_response.get("response", [])
    
    for fixture in fixtures_data:
        try:
            fixture_info = fixture.get("fixture", {})
            league_data = fixture.get("league", {})
            teams_data = fixture.get("teams", {})
            
            home_team = teams_data.get("home", {})
            away_team = teams_data.get("away", {})
            
            is_home = home_team.get("id") == team_id
            
            fixture_dto = TeamFixtureDTO(
                fixture_id=fixture_info.get("id"),
                league_id=league_data.get("id"),
                league_name=league_data.get("name", ""),
                home_team_id=home_team.get("id"),
                home_team_name=home_team.get("name", ""),
                away_team_id=away_team.get("id"),
                away_team_name=away_team.get("name", ""),
                date_utc=datetime.fromisoformat(
                    fixture_info.get("date", "").replace("Z", "+00:00")
                ),
                is_home=is_home
            )
            fixtures.append(fixture_dto)
        except (KeyError, ValueError, TypeError):
            continue
    
    return fixtures


@router.get("/{team_id}/stats", response_model=TeamStatsDTO)
async def get_team_stats(
    team_id: int,
    season: int = Query(..., description="Año de la temporada"),
    league_id: int = Query(39, description="ID de la liga (necesario para Football-Data.org)"),
    api_client = Depends(get_football_api_client),
    cache: InMemoryCache = Depends(get_cache)
) -> TeamStatsDTO:
    """
    Obtiene estadísticas de un equipo en una temporada.
    
    Args:
        team_id: ID del equipo
        season: Año de la temporada
        league_id: ID de la liga (necesario para Football-Data.org)
        api_client: Cliente de API inyectado
        cache: Caché inyectado
        
    Returns:
        Estadísticas del equipo
    """
    # Construir clave de caché
    cache_key = f"team-stats:{team_id}:{season}:{league_id}"
    
    # Verificar caché
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    try:
        # Detectar tipo de cliente
        if isinstance(api_client, FootballDataOrgClient):
            # Convertir ID de liga a código
            league_code = get_league_code_from_id(league_id)
            if not league_code:
                raise HTTPException(
                    status_code=400,
                    detail=f"Liga ID {league_id} no soportada. "
                           f"Ligas soportadas: 39/2021 (PL), 140/2014 (PD), 78/2002 (BL1), "
                           f"135/2019 (SA), 61/2015 (FL1), 2/2001 (CL), 3/2000 (EL), 848/2013 (CLI)"
                )
            
            # Obtener estadísticas desde la tabla de posiciones
            api_response = api_client.get_team_stats_from_standings(team_id, league_code)
        else:
            # API-Football (comportamiento original)
            api_response = api_client.get_team_stats(team_id, season)
        
        # Transformar respuesta
        stats = _parse_team_stats_from_api(api_response)
        
        # Guardar en caché
        cache.set(cache_key, stats)
        
        return stats
        
    except FootballAPIError as e:
        raise HTTPException(
            status_code=e.status_code or 500,
            detail=f"Error al obtener estadísticas del equipo: {e.message}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado: {str(e)}"
        )


@router.get("/{team_id}/fixtures", response_model=List[TeamFixtureDTO])
async def get_team_fixtures(
    team_id: int,
    season: int = Query(..., description="Año de la temporada"),
    next_n: int = Query(5, description="Número de partidos a obtener", ge=1, le=20),
    api_client = Depends(get_football_api_client),
    cache: InMemoryCache = Depends(get_cache)
) -> List[TeamFixtureDTO]:
    """
    Obtiene los próximos N partidos de un equipo.
    
    Args:
        team_id: ID del equipo
        season: Año de la temporada
        next_n: Número de partidos a obtener (1-20)
        api_client: Cliente de API inyectado
        cache: Caché inyectado
        
    Returns:
        Lista de fixtures del equipo
    """
    # Construir clave de caché
    cache_key = f"team-fixtures:{team_id}:{season}:{next_n}"
    
    # Verificar caché
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    try:
        # Detectar tipo de cliente
        if isinstance(api_client, FootballDataOrgClient):
            # Football-Data.org
            api_response = api_client.get_team_matches(team_id, limit=next_n, status="SCHEDULED")
            # Adaptar respuesta
            api_response = adapt_football_data_org_team_fixtures(api_response, team_id)
        else:
            # API-Football (comportamiento original)
            api_response = api_client.get_team_fixtures(team_id, season, next_n)
        
        # Transformar respuesta
        fixtures = _parse_team_fixtures_from_api(api_response, team_id)
        
        # Guardar en caché
        cache.set(cache_key, fixtures)
        
        return fixtures
        
    except FootballAPIError as e:
        raise HTTPException(
            status_code=e.status_code or 500,
            detail=f"Error al obtener fixtures del equipo: {e.message}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado: {str(e)}"
        )

