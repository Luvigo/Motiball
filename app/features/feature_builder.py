"""
Módulo para construir features (características) a partir de estadísticas de equipos.

Este módulo extrae variables numéricas que pueden ser usadas tanto en modelos
rule-based como en futuros modelos de machine learning.
"""
from dataclasses import dataclass
from typing import Dict, Any, Optional
from app.utils.stats_parser import get_team_stats_robust, TeamStatsParsed
from app.utils.logger import app_logger


@dataclass
class MatchFeatures:
    """
    Features numéricas extraídas de estadísticas de equipos y head-to-head.
    
    Estas características se calculan a partir de:
    - Estadísticas de la temporada del equipo local
    - Estadísticas de la temporada del equipo visitante
    - Historial de enfrentamientos directos (head-to-head)
    - Forma reciente (si está disponible)
    
    Todas las tasas y promedios están normalizados para facilitar su uso
    en modelos de predicción.
    """
    
    # Tasas de victoria
    home_win_rate: float = 0.0  # Victorias / Partidos jugados (equipo local)
    away_win_rate: float = 0.0  # Victorias / Partidos jugados (equipo visitante)
    
    # Promedios de goles por partido
    home_goals_for_per_match: float = 0.0  # Goles a favor por partido (local)
    home_goals_against_per_match: float = 0.0  # Goles en contra por partido (local)
    away_goals_for_per_match: float = 0.0  # Goles a favor por partido (visitante)
    away_goals_against_per_match: float = 0.0  # Goles en contra por partido (visitante)
    
    # Forma reciente (score basado en últimos N partidos: W=3, D=1, L=0)
    home_recent_form_score: float = 0.0  # Score de forma reciente del equipo local
    away_recent_form_score: float = 0.0  # Score de forma reciente del equipo visitante
    
    # Head-to-head (tasas basadas en enfrentamientos históricos)
    h2h_home_win_rate: float = 0.0  # % victorias del equipo local en H2H
    h2h_away_win_rate: float = 0.0  # % victorias del equipo visitante en H2H
    h2h_draw_rate: float = 0.0  # % empates en H2H
    
    # Fuente de datos (para logging y debugging)
    data_source_home: str = "unknown"  # Fuente de datos del equipo local
    data_source_away: str = "unknown"  # Fuente de datos del equipo visitante
    
    # Features adicionales
    home_goals_difference_per_match: float = 0.0  # Diferencia de goles por partido (local)
    away_goals_difference_per_match: float = 0.0  # Diferencia de goles por partido (visitante)
    home_draw_rate: float = 0.0  # Tasa de empates del equipo local
    away_draw_rate: float = 0.0  # Tasa de empates del equipo visitante
    home_loss_rate: float = 0.0  # Tasa de derrotas del equipo local
    away_loss_rate: float = 0.0  # Tasa de derrotas del equipo visitante
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte las features a un diccionario para facilitar su serialización.
        
        Returns:
            Dict con todas las features (floats y strings)
        """
        return {
            "home_win_rate": self.home_win_rate,
            "away_win_rate": self.away_win_rate,
            "home_goals_for_per_match": self.home_goals_for_per_match,
            "home_goals_against_per_match": self.home_goals_against_per_match,
            "away_goals_for_per_match": self.away_goals_for_per_match,
            "away_goals_against_per_match": self.away_goals_against_per_match,
            "home_recent_form_score": self.home_recent_form_score,
            "away_recent_form_score": self.away_recent_form_score,
            "h2h_home_win_rate": self.h2h_home_win_rate,
            "h2h_away_win_rate": self.h2h_away_win_rate,
            "h2h_draw_rate": self.h2h_draw_rate,
            "home_goals_difference_per_match": self.home_goals_difference_per_match,
            "away_goals_difference_per_match": self.away_goals_difference_per_match,
            "home_draw_rate": self.home_draw_rate,
            "away_draw_rate": self.away_draw_rate,
            "home_loss_rate": self.home_loss_rate,
            "away_loss_rate": self.away_loss_rate,
            "data_source_home": self.data_source_home,
            "data_source_away": self.data_source_away,
        }


def _safe_divide(numerator: float, denominator: float) -> float:
    """
    División segura que evita división por cero.
    
    Args:
        numerator: Numerador
        denominator: Denominador
        
    Returns:
        Resultado de la división o 0.0 si el denominador es 0
    """
    if denominator == 0:
        return 0.0
    return numerator / denominator


def _calculate_form_score(recent_matches: Dict[str, Any], team_id: int) -> float:
    """
    Calcula un score de forma reciente basado en resultados de partidos.
    
    Sistema de puntuación:
    - Victoria (W): 3 puntos
    - Empate (D): 1 punto
    - Derrota (L): 0 puntos
    
    Args:
        recent_matches: Dict con información de partidos recientes de la API
        team_id: ID del equipo para el cual calcular la forma
        
    Returns:
        Score promedio de forma reciente (0.0 si no hay datos)
    """
    if not recent_matches or "response" not in recent_matches:
        return 0.0
    
    fixtures = recent_matches.get("response", [])
    if not fixtures:
        return 0.0
    
    total_score = 0.0
    valid_matches = 0
    
    for fixture in fixtures:
        # Intentar obtener el resultado del partido
        score_data = fixture.get("score", {})
        fulltime = score_data.get("fulltime", {})
        home_goals = fulltime.get("home")
        away_goals = fulltime.get("away")
        
        # Si el partido ya se jugó y tiene resultado
        if home_goals is not None and away_goals is not None:
            teams_data = fixture.get("teams", {})
            home_team_id = teams_data.get("home", {}).get("id")
            away_team_id = teams_data.get("away", {}).get("id")
            
            # Determinar si el equipo ganó, empató o perdió desde su perspectiva
            if team_id == home_team_id:
                # El equipo jugó como local
                if home_goals > away_goals:
                    total_score += 3.0  # Victoria
                elif home_goals == away_goals:
                    total_score += 1.0  # Empate
                else:
                    total_score += 0.0  # Derrota
            elif team_id == away_team_id:
                # El equipo jugó como visitante
                if away_goals > home_goals:
                    total_score += 3.0  # Victoria
                elif away_goals == home_goals:
                    total_score += 1.0  # Empate
                else:
                    total_score += 0.0  # Derrota
            else:
                # Este partido no involucra al equipo que estamos evaluando
                continue
            
            valid_matches += 1
    
    return _safe_divide(total_score, valid_matches)


def build_match_features(
    home_team_stats: Dict[str, Any],
    away_team_stats: Dict[str, Any],
    h2h_data: Dict[str, Any],
    home_team_id: int,
    away_team_id: int,
    league_id: int,
    season: int,
    is_football_data_org: bool = False,
    api_client: Any = None,
    home_recent_matches: Optional[Dict[str, Any]] = None,
    away_recent_matches: Optional[Dict[str, Any]] = None,
) -> MatchFeatures:
    """
    Construye un objeto MatchFeatures a partir de estadísticas de equipos y H2H.
    
    Esta función extrae y calcula todas las características numéricas necesarias
    para realizar una predicción basada en reglas o para alimentar un modelo ML.
    
    Usa un parser robusto con fallbacks para asegurar que los datos se extraigan
    correctamente incluso si la estructura de la API varía.
    
    Args:
        home_team_stats: Dict con estadísticas del equipo local (de la API)
        away_team_stats: Dict con estadísticas del equipo visitante (de la API)
        h2h_data: Dict con datos de head-to-head entre ambos equipos
        home_team_id: ID del equipo local
        away_team_id: ID del equipo visitante
        league_id: ID de la liga
        season: Temporada
        is_football_data_org: Si es cliente Football-Data.org
        api_client: Cliente de API (para fallbacks)
        home_recent_matches: Dict opcional con partidos recientes del equipo local
        away_recent_matches: Dict opcional con partidos recientes del equipo visitante
        
    Returns:
        MatchFeatures con todas las características calculadas
    """
    features = MatchFeatures()
    
    # Usar parser robusto para estadísticas del equipo local
    if api_client is not None:
        home_stats_parsed, _ = get_team_stats_robust(
            api_client, home_team_id, league_id, season, is_football_data_org
        )
    else:
        # Fallback: parsear desde el dict proporcionado
        from app.utils.stats_parser import parse_team_stats_from_api_response
        home_stats_parsed = parse_team_stats_from_api_response(
            home_team_stats, home_team_id, league_id, season
        )
    
    # Asignar features del equipo local
    features.home_win_rate = home_stats_parsed.win_rate
    features.home_goals_for_per_match = home_stats_parsed.goals_for_per_match
    features.home_goals_against_per_match = home_stats_parsed.goals_against_per_match
    features.home_goals_difference_per_match = (
        home_stats_parsed.goals_for_per_match - home_stats_parsed.goals_against_per_match
    )
    
    # Calcular tasas adicionales
    if home_stats_parsed.matches_played > 0:
        features.home_draw_rate = home_stats_parsed.draws / home_stats_parsed.matches_played
        features.home_loss_rate = home_stats_parsed.losses / home_stats_parsed.matches_played
    else:
        features.home_draw_rate = 0.0
        features.home_loss_rate = 0.0
    
    # Usar parser robusto para estadísticas del equipo visitante
    if api_client is not None:
        away_stats_parsed, _ = get_team_stats_robust(
            api_client, away_team_id, league_id, season, is_football_data_org
        )
    else:
        # Fallback: parsear desde el dict proporcionado
        from app.utils.stats_parser import parse_team_stats_from_api_response
        away_stats_parsed = parse_team_stats_from_api_response(
            away_team_stats, away_team_id, league_id, season
        )
    
    # Asignar features del equipo visitante
    features.away_win_rate = away_stats_parsed.win_rate
    features.away_goals_for_per_match = away_stats_parsed.goals_for_per_match
    features.away_goals_against_per_match = away_stats_parsed.goals_against_per_match
    features.away_goals_difference_per_match = (
        away_stats_parsed.goals_for_per_match - away_stats_parsed.goals_against_per_match
    )
    
    # Calcular tasas adicionales
    if away_stats_parsed.matches_played > 0:
        features.away_draw_rate = away_stats_parsed.draws / away_stats_parsed.matches_played
        features.away_loss_rate = away_stats_parsed.losses / away_stats_parsed.matches_played
    else:
        features.away_draw_rate = 0.0
        features.away_loss_rate = 0.0
    
    # Almacenar fuente de datos para logging
    features.data_source_home = home_stats_parsed.data_source
    features.data_source_away = away_stats_parsed.data_source
    
    # Calcular forma reciente (si hay datos disponibles)
    if home_recent_matches:
        features.home_recent_form_score = _calculate_form_score(home_recent_matches, home_team_id)
    else:
        features.home_recent_form_score = 0.0
    
    if away_recent_matches:
        features.away_recent_form_score = _calculate_form_score(away_recent_matches, away_team_id)
    else:
        features.away_recent_form_score = 0.0
    
    # Extraer y calcular estadísticas de head-to-head
    h2h_fixtures = h2h_data.get("response", [])
    total_h2h_matches = len(h2h_fixtures)
    
    if total_h2h_matches > 0:
        h2h_home_wins = 0
        h2h_away_wins = 0
        h2h_draws = 0
        
        for fixture in h2h_fixtures:
            score_data = fixture.get("score", {})
            fulltime = score_data.get("fulltime", {})
            home_goals = fulltime.get("home")
            away_goals = fulltime.get("away")
            
            # Solo contar partidos que ya se jugaron
            if home_goals is not None and away_goals is not None:
                if home_goals > away_goals:
                    h2h_home_wins += 1
                elif away_goals > home_goals:
                    h2h_away_wins += 1
                else:
                    h2h_draws += 1
        
        # Calcular tasas de H2H
        features.h2h_home_win_rate = _safe_divide(h2h_home_wins, total_h2h_matches)
        features.h2h_away_win_rate = _safe_divide(h2h_away_wins, total_h2h_matches)
        features.h2h_draw_rate = _safe_divide(h2h_draws, total_h2h_matches)
    else:
        # Si no hay datos de H2H, todas las tasas quedan en 0.0
        features.h2h_home_win_rate = 0.0
        features.h2h_away_win_rate = 0.0
        features.h2h_draw_rate = 0.0
    
    return features

