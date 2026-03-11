"""
Servicio para calcular resumen de apuestas (mercados adicionales).

Calcula probabilidades para mercados típicos de casas de apuestas
usando las probabilidades 1X2 y estadísticas de goles.
"""
import math
from typing import Dict, Any, Optional
from dataclasses import dataclass

from app.features.feature_builder import MatchFeatures
from app.services.prediction_service import PredictionResult


@dataclass
class BettingSummary:
    """
    Resumen de mercados de apuestas calculados.
    """
    # Doble oportunidad
    double_chance_1x: float = 0.0  # P(Home) + P(Draw)
    double_chance_x2: float = 0.0  # P(Draw) + P(Away)
    double_chance_12: float = 0.0  # P(Home) + P(Away)
    
    # Over/Under
    over_1_5: float = 0.0  # Probabilidad de más de 1.5 goles
    over_2_5: float = 0.0  # Probabilidad de más de 2.5 goles
    under_1_5: float = 0.0  # Probabilidad de menos de 1.5 goles
    under_2_5: float = 0.0  # Probabilidad de menos de 2.5 goles
    
    # BTTS (Both Teams To Score)
    btts_yes: float = 0.0  # Probabilidad de que ambos equipos marquen
    btts_no: float = 0.0  # Probabilidad de que no marquen ambos
    
    # Draw No Bet
    dnb_home: float = 0.0  # Draw No Bet para equipo local
    dnb_away: float = 0.0  # Draw No Bet para equipo visitante
    
    # Flags
    has_goals_data: bool = False  # Si hay datos suficientes para Over/Under y BTTS
    
    def to_dict(self) -> Dict[str, float]:
        """Convierte a diccionario para serialización."""
        return {
            "double_chance_1x": self.double_chance_1x,
            "double_chance_x2": self.double_chance_x2,
            "double_chance_12": self.double_chance_12,
            "over_1_5": self.over_1_5,
            "over_2_5": self.over_2_5,
            "under_1_5": self.under_1_5,
            "under_2_5": self.under_2_5,
            "btts_yes": self.btts_yes,
            "btts_no": self.btts_no,
            "dnb_home": self.dnb_home,
            "dnb_away": self.dnb_away,
            "has_goals_data": self.has_goals_data,
        }


def poisson_probability(lambda_param: float, k: int) -> float:
    """
    Calcula la probabilidad de Poisson P(X = k) con parámetro lambda.
    
    Args:
        lambda_param: Parámetro lambda (tasa esperada)
        k: Número de eventos
        
    Returns:
        Probabilidad P(X = k)
    """
    if lambda_param <= 0:
        return 0.0
    return (lambda_param ** k) * math.exp(-lambda_param) / math.factorial(k)


def poisson_cumulative(lambda_param: float, max_k: int) -> float:
    """
    Calcula la probabilidad acumulada P(X <= max_k) usando Poisson.
    
    Args:
        lambda_param: Parámetro lambda
        max_k: Valor máximo (inclusive)
        
    Returns:
        Probabilidad acumulada
    """
    if lambda_param <= 0:
        return 1.0 if max_k >= 0 else 0.0
    
    cumulative = 0.0
    for k in range(max_k + 1):
        cumulative += poisson_probability(lambda_param, k)
    return cumulative


def calculate_betting_summary(
    prediction: PredictionResult,
    features: MatchFeatures
) -> BettingSummary:
    """
    Calcula el resumen de mercados de apuestas.
    
    Args:
        prediction: Resultado de la predicción 1X2
        features: Features del partido
        
    Returns:
        BettingSummary con todos los mercados calculados
    """
    summary = BettingSummary()
    
    # 1. Doble oportunidad (directo desde probabilidades 1X2)
    summary.double_chance_1x = prediction.home_win_probability + prediction.draw_probability
    summary.double_chance_x2 = prediction.draw_probability + prediction.away_win_probability
    summary.double_chance_12 = prediction.home_win_probability + prediction.away_win_probability
    
    # 2. Draw No Bet (renormalizado sin empate)
    total_without_draw = prediction.home_win_probability + prediction.away_win_probability
    if total_without_draw > 0:
        summary.dnb_home = prediction.home_win_probability / total_without_draw
        summary.dnb_away = prediction.away_win_probability / total_without_draw
    else:
        summary.dnb_home = 0.5
        summary.dnb_away = 0.5
    
    # 3. Over/Under y BTTS (requieren estimación de goles)
    # Calcular lambda (goles esperados) para cada equipo
    lambda_home = 0.0
    lambda_away = 0.0
    
    # Estimar lambda_home: promedio de goles a favor del local y goles en contra del visitante
    if features.home_goals_for_per_match > 0 or features.away_goals_against_per_match > 0:
        lambda_home = (
            features.home_goals_for_per_match + features.away_goals_against_per_match
        ) / 2.0
        # Añadir pequeña ventaja de jugar en casa
        lambda_home *= 1.1
    
    if features.away_goals_for_per_match > 0 or features.home_goals_against_per_match > 0:
        lambda_away = (
            features.away_goals_for_per_match + features.home_goals_against_per_match
        ) / 2.0
    
    # Si no hay datos de goles, usar valores por defecto conservadores
    if lambda_home == 0 and lambda_away == 0:
        # Valores por defecto basados en promedio de liga
        lambda_home = 1.2
        lambda_away = 1.0
        summary.has_goals_data = False
    else:
        summary.has_goals_data = True
    
    # Calcular probabilidades Over/Under usando Poisson
    lambda_total = lambda_home + lambda_away
    
    # Over 1.5: P(total > 1.5) = 1 - P(total <= 1)
    summary.over_1_5 = 1.0 - poisson_cumulative(lambda_total, 1)
    
    # Over 2.5: P(total > 2.5) = 1 - P(total <= 2)
    summary.over_2_5 = 1.0 - poisson_cumulative(lambda_total, 2)
    
    # Under 1.5: P(total < 1.5) = P(total <= 1)
    summary.under_1_5 = poisson_cumulative(lambda_total, 1)
    
    # Under 2.5: P(total < 2.5) = P(total <= 2)
    summary.under_2_5 = poisson_cumulative(lambda_total, 2)
    
    # 4. BTTS (Both Teams To Score)
    # P(BTTS) = P(home scores) * P(away scores)
    # Usando Poisson: P(team scores) = 1 - P(team scores 0)
    p_home_scores = 1.0 - poisson_probability(lambda_home, 0)
    p_away_scores = 1.0 - poisson_probability(lambda_away, 0)
    
    summary.btts_yes = p_home_scores * p_away_scores
    summary.btts_no = 1.0 - summary.btts_yes
    
    return summary


def get_recommended_betting_markets(summary: BettingSummary) -> Dict[str, Any]:
    """
    Obtiene los mercados recomendados del resumen.
    
    Args:
        summary: BettingSummary calculado
        
    Returns:
        Dict con mercados recomendados y sus probabilidades
    """
    markets = {}
    
    # Doble oportunidad recomendada
    dc_options = {
        "1X": summary.double_chance_1x,
        "X2": summary.double_chance_x2,
        "12": summary.double_chance_12
    }
    best_dc = max(dc_options.items(), key=lambda x: x[1])
    markets["double_chance_recommended"] = {
        "market": best_dc[0],
        "probability": best_dc[1]
    }
    
    # Over/Under recomendado
    if summary.has_goals_data:
        if summary.over_2_5 > 0.5:
            markets["over_under_recommended"] = {
                "market": "Over 2.5",
                "probability": summary.over_2_5
            }
        else:
            markets["over_under_recommended"] = {
                "market": "Under 2.5",
                "probability": summary.under_2_5
            }
    
    # BTTS recomendado
    if summary.has_goals_data:
        markets["btts_recommended"] = {
            "market": "Sí" if summary.btts_yes > 0.5 else "No",
            "probability": max(summary.btts_yes, summary.btts_no)
        }
    
    # DNB recomendado
    if summary.dnb_home > summary.dnb_away:
        markets["dnb_recommended"] = {
            "market": "Home DNB",
            "probability": summary.dnb_home
        }
    else:
        markets["dnb_recommended"] = {
            "market": "Away DNB",
            "probability": summary.dnb_away
        }
    
    return markets
