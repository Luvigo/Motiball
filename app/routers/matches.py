"""
Router para endpoints relacionados con partidos.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime

from app.dependencies import get_football_api_client, get_cache
from app.services.football_api_client import FootballAPIClient, FootballAPIError
from app.services.football_data_org_client import FootballDataOrgClient
from app.services.cache import InMemoryCache
from app.models.dto import UpcomingMatchDTO, HeadToHeadDTO
from app.utils.api_adapter import adapt_football_data_org_matches, get_league_code_from_id
from app.config import settings

router = APIRouter(prefix="/matches", tags=["matches"])


def _parse_upcoming_match_from_api(api_response: dict) -> List[UpcomingMatchDTO]:
    """
    Transforma la respuesta de la API a una lista de UpcomingMatchDTO.
    
    Args:
        api_response: Respuesta JSON de la API
        
    Returns:
        Lista de UpcomingMatchDTO
    """
    matches = []
    
    # La estructura de la API puede variar, aquí asumimos una estructura común
    fixtures = api_response.get("response", [])
    
    for fixture in fixtures:
        try:
            fixture_data = fixture.get("fixture", {})
            league_data = fixture.get("league", {})
            teams_data = fixture.get("teams", {})
            venue_data = fixture.get("venue", {})
            
            match_dto = UpcomingMatchDTO(
                match_id=fixture_data.get("id"),
                league_id=league_data.get("id"),
                league_name=league_data.get("name", ""),
                home_team_id=teams_data.get("home", {}).get("id"),
                home_team_name=teams_data.get("home", {}).get("name", ""),
                away_team_id=teams_data.get("away", {}).get("id"),
                away_team_name=teams_data.get("away", {}).get("name", ""),
                date_utc=datetime.fromisoformat(
                    fixture_data.get("date", "").replace("Z", "+00:00")
                ),
                stadium_name=venue_data.get("name") if venue_data else None
            )
            matches.append(match_dto)
        except (KeyError, ValueError, TypeError) as e:
            # Si hay un error parseando un partido, lo saltamos
            continue
    
    return matches


def _parse_head_to_head_from_api(
    api_response: dict,
    team1_id: int,
    team2_id: int
) -> HeadToHeadDTO:
    """
    Transforma la respuesta de la API a un HeadToHeadDTO.
    
    Args:
        api_response: Respuesta JSON de la API
        team1_id: ID del primer equipo
        team2_id: ID del segundo equipo
        
    Returns:
        HeadToHeadDTO con la información H2H
    """
    fixtures = api_response.get("response", [])
    
    team1_wins = 0
    team2_wins = 0
    draws = 0
    team1_goals = 0
    team2_goals = 0
    team1_name = ""
    team2_name = ""
    
    for fixture in fixtures:
        teams_data = fixture.get("teams", {})
        score_data = fixture.get("score", {})
        fulltime_score = score_data.get("fulltime", {})
        
        home_team = teams_data.get("home", {})
        away_team = teams_data.get("away", {})
        
        if not team1_name:
            team1_name = home_team.get("name", "")
        if not team2_name:
            team2_name = away_team.get("name", "")
        
        home_goals = fulltime_score.get("home", 0) or 0
        away_goals = fulltime_score.get("away", 0) or 0
        
        team1_goals += home_goals
        team2_goals += away_goals
        
        if home_goals > away_goals:
            team1_wins += 1
        elif away_goals > home_goals:
            team2_wins += 1
        else:
            draws += 1
    
    return HeadToHeadDTO(
        team1_id=team1_id,
        team1_name=team1_name or f"Team {team1_id}",
        team2_id=team2_id,
        team2_name=team2_name or f"Team {team2_id}",
        total_matches=len(fixtures),
        team1_wins=team1_wins,
        draws=draws,
        team2_wins=team2_wins,
        team1_goals=team1_goals,
        team2_goals=team2_goals
    )


@router.get("/upcoming", response_model=List[UpcomingMatchDTO])
async def get_upcoming_matches(
    league_id: int = Query(..., description="ID de la liga"),
    date: str = Query(..., description="Fecha en formato YYYY-MM-DD"),
    date_to: Optional[str] = Query(None, description="Fecha hasta (opcional, para rangos)"),
    api_client = Depends(get_football_api_client),
    cache: InMemoryCache = Depends(get_cache)
) -> List[UpcomingMatchDTO]:
    """
    Obtiene partidos próximos de una liga en una fecha específica.
    
    Soporta tanto API-Football como Football-Data.org.
    
    Args:
        league_id: ID de la liga (API-Football) o código (Football-Data.org)
        date: Fecha en formato YYYY-MM-DD
        api_client: Cliente de API inyectado
        cache: Caché inyectado
        
    Returns:
        Lista de partidos próximos
    """
    # Construir clave de caché (incluir date_to si está presente)
    cache_key = f"upcoming:{league_id}:{date}" + (f":{date_to}" if date_to else "")
    
    # Verificar caché
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    try:
        # Detectar tipo de cliente y llamar al método apropiado
        if isinstance(api_client, FootballDataOrgClient):
            # Convertir ID de liga a código
            league_code = get_league_code_from_id(league_id)
            if not league_code:
                raise HTTPException(
                    status_code=400,
                    detail=f"Liga ID {league_id} no soportada por Football-Data.org. "
                           f"Usa: 39 (PL), 140 (PD), 78 (BL1), 135 (SA), 61 (FL1)"
                )
            
            # Llamar a Football-Data.org
            # Si date_to está especificado, usar rango; si no, solo la fecha específica
            api_response = api_client.get_upcoming_matches(
                league_code, 
                date_from=date, 
                date_to=date_to if date_to else date
            )
            
            # Adaptar respuesta al formato esperado
            api_response = adapt_football_data_org_matches(api_response)
        else:
            # API-Football (comportamiento original)
            api_response = api_client.get_upcoming_matches(league_id, date)
        
        # Transformar respuesta
        matches = _parse_upcoming_match_from_api(api_response)
        
        # Guardar en caché
        cache.set(cache_key, matches)
        
        return matches
        
    except FootballAPIError as e:
        raise HTTPException(
            status_code=e.status_code or 500,
            detail=f"Error al obtener partidos: {e.message}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado: {str(e)}"
        )


@router.get("/head-to-head", response_model=HeadToHeadDTO)
async def get_head_to_head(
    team1_id: int = Query(..., description="ID del primer equipo"),
    team2_id: int = Query(..., description="ID del segundo equipo"),
    api_client = Depends(get_football_api_client),
    cache: InMemoryCache = Depends(get_cache)
) -> HeadToHeadDTO:
    """
    Obtiene información de enfrentamientos directos entre dos equipos.
    
    Args:
        team1_id: ID del primer equipo
        team2_id: ID del segundo equipo
        api_client: Cliente de API inyectado
        cache: Caché inyectado
        
    Returns:
        Información head-to-head
    """
    # Construir clave de caché (ordenamos los IDs para que sea consistente)
    cache_key = f"h2h:{min(team1_id, team2_id)}:{max(team1_id, team2_id)}"
    
    # Verificar caché
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return cached_data
    
    try:
        # Llamar a la API (ambos clientes tienen el mismo método)
        api_response = api_client.get_head_to_head(team1_id, team2_id)
        
        # Transformar respuesta
        h2h_data = _parse_head_to_head_from_api(api_response, team1_id, team2_id)
        
        # Guardar en caché
        cache.set(cache_key, h2h_data)
        
        return h2h_data
        
    except FootballAPIError as e:
        raise HTTPException(
            status_code=e.status_code or 500,
            detail=f"Error al obtener head-to-head: {e.message}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado: {str(e)}"
        )

