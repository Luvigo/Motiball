"""
Data Transfer Objects (DTOs) usando Pydantic.
Esquemas para estructurar las respuestas de los endpoints.
"""
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, Any


class UpcomingMatchDTO(BaseModel):
    """DTO para partidos próximos."""
    
    match_id: int = Field(..., description="ID único del partido")
    league_id: int = Field(..., description="ID de la liga")
    league_name: str = Field(..., description="Nombre de la liga")
    home_team_id: int = Field(..., description="ID del equipo local")
    home_team_name: str = Field(..., description="Nombre del equipo local")
    away_team_id: int = Field(..., description="ID del equipo visitante")
    away_team_name: str = Field(..., description="Nombre del equipo visitante")
    date_utc: datetime = Field(..., description="Fecha y hora del partido en UTC")
    stadium_name: Optional[str] = Field(None, description="Nombre del estadio")
    
    class Config:
        json_schema_extra = {
            "example": {
                "match_id": 12345,
                "league_id": 39,
                "league_name": "Premier League",
                "home_team_id": 50,
                "home_team_name": "Manchester City",
                "away_team_id": 49,
                "away_team_name": "Chelsea",
                "date_utc": "2024-03-15T15:00:00Z",
                "stadium_name": "Etihad Stadium"
            }
        }


class TeamStatsDTO(BaseModel):
    """DTO para estadísticas de un equipo."""
    
    team_id: int = Field(..., description="ID del equipo")
    team_name: str = Field(..., description="Nombre del equipo")
    season: int = Field(..., description="Año de la temporada")
    matches_played: int = Field(..., description="Partidos jugados")
    wins: int = Field(..., description="Victorias")
    draws: int = Field(..., description="Empates")
    losses: int = Field(..., description="Derrotas")
    goals_for: int = Field(..., description="Goles a favor")
    goals_against: int = Field(..., description="Goles en contra")
    goals_difference: int = Field(..., description="Diferencia de goles")
    points: Optional[int] = Field(None, description="Puntos en la liga")
    
    class Config:
        json_schema_extra = {
            "example": {
                "team_id": 50,
                "team_name": "Manchester City",
                "season": 2024,
                "matches_played": 30,
                "wins": 20,
                "draws": 5,
                "losses": 5,
                "goals_for": 65,
                "goals_against": 25,
                "goals_difference": 40,
                "points": 65
            }
        }


class HeadToHeadDTO(BaseModel):
    """DTO para información de enfrentamientos directos."""
    
    team1_id: int = Field(..., description="ID del primer equipo")
    team1_name: str = Field(..., description="Nombre del primer equipo")
    team2_id: int = Field(..., description="ID del segundo equipo")
    team2_name: str = Field(..., description="Nombre del segundo equipo")
    total_matches: int = Field(..., description="Total de partidos jugados")
    team1_wins: int = Field(..., description="Victorias del equipo 1")
    draws: int = Field(..., description="Empates")
    team2_wins: int = Field(..., description="Victorias del equipo 2")
    team1_goals: int = Field(..., description="Goles del equipo 1")
    team2_goals: int = Field(..., description="Goles del equipo 2")
    
    class Config:
        json_schema_extra = {
            "example": {
                "team1_id": 50,
                "team1_name": "Manchester City",
                "team2_id": 49,
                "team2_name": "Chelsea",
                "total_matches": 10,
                "team1_wins": 6,
                "draws": 2,
                "team2_wins": 2,
                "team1_goals": 18,
                "team2_goals": 10
            }
        }


class TeamFixtureDTO(BaseModel):
    """DTO para fixtures de un equipo."""
    
    fixture_id: int = Field(..., description="ID del fixture")
    league_id: int = Field(..., description="ID de la liga")
    league_name: str = Field(..., description="Nombre de la liga")
    home_team_id: int = Field(..., description="ID del equipo local")
    home_team_name: str = Field(..., description="Nombre del equipo local")
    away_team_id: int = Field(..., description="ID del equipo visitante")
    away_team_name: str = Field(..., description="Nombre del equipo visitante")
    date_utc: datetime = Field(..., description="Fecha y hora del partido")
    is_home: bool = Field(..., description="True si el equipo juega en casa")
    
    class Config:
        json_schema_extra = {
            "example": {
                "fixture_id": 12345,
                "league_id": 39,
                "league_name": "Premier League",
                "home_team_id": 50,
                "home_team_name": "Manchester City",
                "away_team_id": 49,
                "away_team_name": "Chelsea",
                "date_utc": "2024-03-20T15:00:00Z",
                "is_home": True
            }
        }


class MatchPredictionRequest(BaseModel):
    """DTO para solicitud de predicción de un partido."""
    
    home_team_id: int = Field(..., description="ID del equipo local")
    away_team_id: int = Field(..., description="ID del equipo visitante")
    league_id: int = Field(..., description="ID de la liga")
    season: int = Field(..., description="Año de la temporada")
    match_date: datetime = Field(..., description="Fecha del partido")
    
    class Config:
        json_schema_extra = {
            "example": {
                "home_team_id": 50,
                "away_team_id": 49,
                "league_id": 39,
                "season": 2024,
                "match_date": "2024-12-01T20:00:00Z"
            }
        }


class BettingSummaryDTO(BaseModel):
    """DTO para resumen de mercados de apuestas."""
    
    double_chance_1x: float = Field(..., description="Probabilidad 1X (Home o Draw)", ge=0.0, le=1.0)
    double_chance_x2: float = Field(..., description="Probabilidad X2 (Draw o Away)", ge=0.0, le=1.0)
    double_chance_12: float = Field(..., description="Probabilidad 12 (Home o Away)", ge=0.0, le=1.0)
    over_1_5: Optional[float] = Field(None, description="Probabilidad Over 1.5 goles", ge=0.0, le=1.0)
    over_2_5: Optional[float] = Field(None, description="Probabilidad Over 2.5 goles", ge=0.0, le=1.0)
    under_1_5: Optional[float] = Field(None, description="Probabilidad Under 1.5 goles", ge=0.0, le=1.0)
    under_2_5: Optional[float] = Field(None, description="Probabilidad Under 2.5 goles", ge=0.0, le=1.0)
    btts_yes: Optional[float] = Field(None, description="Probabilidad Both Teams To Score (Sí)", ge=0.0, le=1.0)
    btts_no: Optional[float] = Field(None, description="Probabilidad Both Teams To Score (No)", ge=0.0, le=1.0)
    dnb_home: float = Field(..., description="Draw No Bet - Home", ge=0.0, le=1.0)
    dnb_away: float = Field(..., description="Draw No Bet - Away", ge=0.0, le=1.0)
    has_goals_data: bool = Field(..., description="Si hay datos suficientes para Over/Under y BTTS")


class MatchPredictionResponse(BaseModel):
    """DTO para respuesta de predicción de un partido."""
    
    home_team_id: int = Field(..., description="ID del equipo local")
    away_team_id: int = Field(..., description="ID del equipo visitante")
    league_id: int = Field(..., description="ID de la liga")
    season: int = Field(..., description="Año de la temporada")
    home_win_probability: float = Field(..., description="Probabilidad de victoria local (0.0 - 1.0)", ge=0.0, le=1.0)
    draw_probability: float = Field(..., description="Probabilidad de empate (0.0 - 1.0)", ge=0.0, le=1.0)
    away_win_probability: float = Field(..., description="Probabilidad de victoria visitante (0.0 - 1.0)", ge=0.0, le=1.0)
    recommended_outcome: str = Field(..., description="Resultado recomendado: HOME, DRAW o AWAY")
    explanation: str = Field(..., description="Explicación textual de la predicción")
    features: Optional[dict[str, Any]] = Field(None, description="Features usadas en la predicción (para debugging)")
    betting_summary: Optional[BettingSummaryDTO] = Field(None, description="Resumen de mercados de apuestas")
    
    class Config:
        json_schema_extra = {
            "example": {
                "home_team_id": 50,
                "away_team_id": 49,
                "league_id": 39,
                "season": 2024,
                "home_win_probability": 0.45,
                "draw_probability": 0.25,
                "away_win_probability": 0.30,
                "recommended_outcome": "HOME",
                "explanation": "El equipo local tiene mejor tasa de victorias, mejor promedio de goles a favor y la ventaja de jugar en casa. Probabilidad de victoria local: 45.0%",
                "features": {
                    "home_win_rate": 0.67,
                    "away_win_rate": 0.50,
                    "home_goals_for_per_match": 2.17,
                    "away_goals_for_per_match": 1.83
                }
            }
        }

