"""
Parser robusto para extraer estadísticas de equipos desde diferentes fuentes.

Maneja múltiples estructuras de datos y proporciona fallbacks cuando
los datos principales no están disponibles.
"""
from typing import Dict, Any, Optional, Tuple
from app.utils.logger import app_logger


class TeamStatsParsed:
    """Estadísticas parseadas de un equipo."""
    
    def __init__(self):
        self.matches_played: int = 0
        self.wins: int = 0
        self.draws: int = 0
        self.losses: int = 0
        self.goals_for: int = 0
        self.goals_against: int = 0
        self.goals_for_per_match: float = 0.0
        self.goals_against_per_match: float = 0.0
        self.win_rate: float = 0.0
        self.data_source: str = "unknown"


def _safe_get_nested(data: Dict[str, Any], *keys, default: Any = 0) -> Any:
    """
    Obtiene un valor anidado de forma segura.
    
    Args:
        data: Diccionario base
        *keys: Claves anidadas
        default: Valor por defecto si no se encuentra
        
    Returns:
        Valor encontrado o default
    """
    current = data
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key, {})
        else:
            return default
    return current if current is not None else default


def parse_team_stats_from_api_response(
    api_response: Dict[str, Any],
    team_id: int,
    league_id: int,
    season: int
) -> TeamStatsParsed:
    """
    Parsea estadísticas de un equipo desde la respuesta de la API.
    
    Intenta múltiples rutas de acceso a los datos para ser robusto.
    
    Args:
        api_response: Respuesta JSON de la API
        team_id: ID del equipo (para logging)
        league_id: ID de la liga (para logging)
        season: Temporada (para logging)
        
    Returns:
        TeamStatsParsed con las estadísticas extraídas
    """
    stats = TeamStatsParsed()
    stats.data_source = "team_stats_endpoint"
    
    response_data = api_response.get("response", {})
    if not response_data:
        app_logger.warning(
            f"No 'response' key found for team {team_id}, league {league_id}, season {season}"
        )
        return stats
    
    fixtures_data = response_data.get("fixtures", {})
    goals_data = response_data.get("goals", {})
    
    # Intentar múltiples rutas para matches_played
    matches_value = (
        _safe_get_nested(fixtures_data, "played", "total") or
        _safe_get_nested(fixtures_data, "playedGames") or
        fixtures_data.get("played", 0) or
        0
    )
    # Si matches_played es un dict, extraer el valor numérico
    if isinstance(matches_value, dict):
        matches_value = matches_value.get("total", 0) or matches_value.get("playedGames", 0) or 0
    stats.matches_played = int(matches_value) if matches_value else 0
    
    # Intentar múltiples rutas para wins
    wins_value = (
        _safe_get_nested(fixtures_data, "wins", "total") or
        fixtures_data.get("won", 0) or
        0
    )
    # Si wins es un dict, extraer el valor numérico
    if isinstance(wins_value, dict):
        wins_value = wins_value.get("total", 0) or wins_value.get("won", 0) or 0
    stats.wins = int(wins_value) if wins_value else 0
    
    # Intentar múltiples rutas para draws
    draws_value = (
        _safe_get_nested(fixtures_data, "draws", "total") or
        fixtures_data.get("draw", 0) or
        0
    )
    # Si draws es un dict, extraer el valor numérico
    if isinstance(draws_value, dict):
        draws_value = draws_value.get("total", 0) or draws_value.get("draw", 0) or 0
    stats.draws = int(draws_value) if draws_value else 0
    
    # Intentar múltiples rutas para losses
    losses_value = (
        _safe_get_nested(fixtures_data, "loses", "total") or
        fixtures_data.get("lost", 0) or
        0
    )
    # Si losses es un dict, extraer el valor numérico
    if isinstance(losses_value, dict):
        losses_value = losses_value.get("total", 0) or losses_value.get("lost", 0) or 0
    stats.losses = int(losses_value) if losses_value else 0
    
    # Intentar múltiples rutas para goals_for
    goals_for_value = (
        _safe_get_nested(goals_data, "for", "total", "total") or
        _safe_get_nested(goals_data, "for", "total") or
        goals_data.get("goalsFor", 0) or
        0
    )
    # Si goals_for es un dict, extraer el valor numérico
    if isinstance(goals_for_value, dict):
        goals_for_value = goals_for_value.get("total", {}).get("total", 0) or goals_for_value.get("total", 0) or goals_for_value.get("goalsFor", 0) or 0
    stats.goals_for = int(goals_for_value) if goals_for_value else 0
    
    # Intentar múltiples rutas para goals_against
    goals_against_value = (
        _safe_get_nested(goals_data, "against", "total", "total") or
        _safe_get_nested(goals_data, "against", "total") or
        goals_data.get("goalsAgainst", 0) or
        0
    )
    # Si goals_against es un dict, extraer el valor numérico
    if isinstance(goals_against_value, dict):
        goals_against_value = goals_against_value.get("total", {}).get("total", 0) or goals_against_value.get("total", 0) or goals_against_value.get("goalsAgainst", 0) or 0
    stats.goals_against = int(goals_against_value) if goals_against_value else 0
    
    # Calcular promedios y tasas
    if stats.matches_played > 0:
        stats.goals_for_per_match = stats.goals_for / stats.matches_played
        stats.goals_against_per_match = stats.goals_against / stats.matches_played
        stats.win_rate = stats.wins / stats.matches_played
    else:
        # Si no hay partidos, los valores quedan en 0
        app_logger.warning(
            f"Team {team_id} (league {league_id}, season {season}): "
            f"matches_played = 0, cannot calculate rates"
        )
    
    # Logging si hay valores en 0 cuando no deberían
    if stats.matches_played == 0:
        app_logger.warning(
            f"Team {team_id} (league {league_id}, season {season}): "
            f"No matches found in stats endpoint. Response structure: "
            f"has_fixtures={bool(fixtures_data)}, has_goals={bool(goals_data)}"
        )
    
    return stats


def parse_stats_from_fixtures(
    fixtures_response: Dict[str, Any],
    team_id: int,
    league_id: int,
    season: int
) -> TeamStatsParsed:
    """
    Calcula estadísticas desde fixtures históricos del equipo.
    
    Fallback cuando el endpoint de stats no tiene datos.
    
    Args:
        fixtures_response: Respuesta de fixtures (puede ser formato API-Football o Football-Data.org)
        team_id: ID del equipo
        league_id: ID de la liga
        season: Temporada
        
    Returns:
        TeamStatsParsed calculado desde fixtures
    """
    stats = TeamStatsParsed()
    stats.data_source = "fixtures-derived"
    
    # Obtener lista de fixtures
    fixtures_list = []
    if "response" in fixtures_response:
        fixtures_list = fixtures_response.get("response", [])
    elif "matches" in fixtures_response:
        fixtures_list = fixtures_response.get("matches", [])
    
    if not fixtures_list:
        app_logger.warning(
            f"Team {team_id} (league {league_id}, season {season}): "
            f"No fixtures found for fallback calculation"
        )
        return stats
    
    # Procesar fixtures para calcular stats
    wins = 0
    draws = 0
    losses = 0
    goals_for = 0
    goals_against = 0
    valid_matches = 0
    
    for fixture in fixtures_list:
        # Obtener equipos
        teams_data = fixture.get("teams", {})
        if not teams_data:
            continue
        
        home_team = teams_data.get("home", {})
        away_team = teams_data.get("away", {})
        
        # Determinar si el equipo jugó como local o visitante
        is_home = False
        if isinstance(home_team, dict):
            is_home = home_team.get("id") == team_id
        elif isinstance(home_team, int):
            is_home = home_team == team_id
        
        # Obtener resultado
        score_data = fixture.get("score", {})
        fulltime = score_data.get("fulltime", {})
        
        home_goals = fulltime.get("home")
        away_goals = fulltime.get("away")
        
        # Si no hay resultado, saltar
        if home_goals is None or away_goals is None:
            continue
        
        valid_matches += 1
        
        # Contar goles
        if is_home:
            goals_for += home_goals
            goals_against += away_goals
            if home_goals > away_goals:
                wins += 1
            elif home_goals == away_goals:
                draws += 1
            else:
                losses += 1
        else:
            goals_for += away_goals
            goals_against += home_goals
            if away_goals > home_goals:
                wins += 1
            elif away_goals == home_goals:
                draws += 1
            else:
                losses += 1
    
    stats.matches_played = valid_matches
    stats.wins = wins
    stats.draws = draws
    stats.losses = losses
    stats.goals_for = goals_for
    stats.goals_against = goals_against
    
    # Calcular promedios
    if valid_matches > 0:
        stats.goals_for_per_match = goals_for / valid_matches
        stats.goals_against_per_match = goals_against / valid_matches
        stats.win_rate = wins / valid_matches
    else:
        app_logger.warning(
            f"Team {team_id} (league {league_id}, season {season}): "
            f"No valid finished fixtures found for stats calculation"
        )
    
    return stats


def get_team_stats_robust(
    api_client: Any,
    team_id: int,
    league_id: int,
    season: int,
    is_football_data_org: bool = False
) -> Tuple[TeamStatsParsed, Optional[Dict[str, Any]]]:
    """
    Obtiene estadísticas de un equipo con fallbacks robustos.
    
    Args:
        api_client: Cliente de API
        team_id: ID del equipo
        league_id: ID de la liga
        season: Temporada
        is_football_data_org: Si es Football-Data.org client
        
    Returns:
        Tuple de (TeamStatsParsed, raw_response para logging)
    """
    from app.utils.api_adapter import get_league_code_from_id
    
    # Intento 1: Obtener desde endpoint de stats
    try:
        if is_football_data_org:
            league_code = get_league_code_from_id(league_id)
            if league_code:
                api_response = api_client.get_team_stats_from_standings(team_id, league_code)
            else:
                api_response = {"response": {}}
        else:
            api_response = api_client.get_team_stats(team_id, season)
        
        stats = parse_team_stats_from_api_response(api_response, team_id, league_id, season)
        
        # Si tenemos datos válidos, retornar
        if stats.matches_played > 0:
            return stats, api_response
        
        # Si no hay datos, intentar fallback
        app_logger.info(
            f"Team {team_id}: Stats endpoint returned 0 matches, trying fixtures fallback"
        )
        
    except Exception as e:
        app_logger.warning(
            f"Team {team_id}: Error getting stats from endpoint: {e}, trying fixtures fallback"
        )
    
    # Fallback: Calcular desde fixtures
    try:
        if is_football_data_org:
            fixtures_response = api_client.get_team_matches(team_id, limit=15, status="FINISHED")
        else:
            fixtures_response = api_client.get_team_fixtures(team_id, season, next_n=15)
        
        stats = parse_stats_from_fixtures(fixtures_response, team_id, league_id, season)
        
        if stats.matches_played > 0:
            return stats, fixtures_response
        else:
            app_logger.warning(
                f"Team {team_id}: Fixtures fallback also returned 0 matches"
            )
            
    except Exception as e:
        app_logger.warning(
            f"Team {team_id}: Error in fixtures fallback: {e}"
        )
    
    # Si todo falla, retornar stats vacías
    stats = TeamStatsParsed()
    stats.data_source = "no_data"
    app_logger.error(
        f"Team {team_id} (league {league_id}, season {season}): "
        f"Could not obtain stats from any source"
    )
    
    return stats, None
