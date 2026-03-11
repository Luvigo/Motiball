"""
Servicio de predicción basado en reglas simples.

Este servicio implementa un modelo rule-based determinista y fácil de entender
que calcula probabilidades 1X2 (Victoria Local / Empate / Victoria Visitante)
a partir de features extraídas de estadísticas de equipos.

NOTA: Este es un modelo simplificado diseñado para ser transparente y fácil de
mejorar. En el futuro, este servicio puede ser reemplazado o complementado por
un modelo de machine learning más sofisticado.
"""
import math
from dataclasses import dataclass
from typing import Literal

from app.features.feature_builder import MatchFeatures


@dataclass
class PredictionResult:
    """
    Resultado de una predicción con probabilidades 1X2 y explicación.
    """
    home_win_probability: float  # Probabilidad de victoria local (0.0 - 1.0)
    draw_probability: float  # Probabilidad de empate (0.0 - 1.0)
    away_win_probability: float  # Probabilidad de victoria visitante (0.0 - 1.0)
    recommended_outcome: Literal["HOME", "DRAW", "AWAY"]  # Resultado recomendado
    explanation: str  # Explicación textual de la predicción


class RuleBasedPredictor:
    """
    Predictor basado en reglas simples y transparentes.
    
    Este predictor calcula un "score" para cada equipo basado en:
    - Tasa de victorias
    - Promedio de goles a favor
    - Promedio de goles en contra (penalización)
    - Forma reciente
    - Historial head-to-head
    - Ventaja de jugar en casa
    
    Luego convierte estos scores en probabilidades usando una transformación
    tipo softmax simplificada.
    """
    
    def __init__(self):
        """
        Inicializa el predictor con los pesos por defecto para cada feature.
        
        Estos pesos pueden ser ajustados empíricamente para mejorar las predicciones.
        """
        # Pesos para cada tipo de feature
        self.win_rate_weight = 2.0  # Peso para tasa de victorias
        self.goals_for_weight = 1.0  # Peso para goles a favor por partido
        self.goals_against_weight = 0.5  # Peso de penalización para goles en contra
        self.form_weight = 0.5  # Peso para forma reciente
        self.h2h_weight = 1.0  # Peso para head-to-head
        self.home_advantage = 0.3  # Ventaja fija por jugar en casa
    
    def predict(self, features: MatchFeatures) -> PredictionResult:
        """
        Calcula probabilidades 1X2 a partir de las features del partido.
        
        Args:
            features: MatchFeatures con todas las características del partido
            
        Returns:
            PredictionResult con probabilidades y explicación
        """
        # Inicializar scores base
        score_home = 0.0
        score_away = 0.0
        
        # Sumar contribución de tasa de victorias
        score_home += features.home_win_rate * self.win_rate_weight
        score_away += features.away_win_rate * self.win_rate_weight
        
        # Sumar contribución de goles a favor
        score_home += features.home_goals_for_per_match * self.goals_for_weight
        score_away += features.away_goals_for_per_match * self.goals_for_weight
        
        # Restar penalización por goles en contra
        score_home -= features.home_goals_against_per_match * self.goals_against_weight
        score_away -= features.away_goals_against_per_match * self.goals_against_weight
        
        # Sumar diferencia de goles (feature adicional)
        score_home += features.home_goals_difference_per_match * 0.5
        score_away += features.away_goals_difference_per_match * 0.5
        
        # Sumar contribución de forma reciente (si está disponible)
        score_home += features.home_recent_form_score * self.form_weight
        score_away += features.away_recent_form_score * self.form_weight
        
        # Sumar contribución de head-to-head
        score_home += features.h2h_home_win_rate * self.h2h_weight
        score_away += features.h2h_away_win_rate * self.h2h_weight
        
        # Añadir ventaja de jugar en casa
        score_home += self.home_advantage
        
        # Convertir scores a probabilidades usando softmax simplificado
        home_exp = math.exp(score_home)
        away_exp = math.exp(score_away)
        # El empate se calcula como un promedio moderado de ambos equipos
        draw_exp = math.exp((score_home + score_away) / 2 * 0.2)
        
        total = home_exp + draw_exp + away_exp
        
        home_prob = home_exp / total
        draw_prob = draw_exp / total
        away_prob = away_exp / total
        
        # Determinar resultado recomendado
        if home_prob >= draw_prob and home_prob >= away_prob:
            recommended = "HOME"
        elif away_prob >= draw_prob and away_prob >= home_prob:
            recommended = "AWAY"
        else:
            recommended = "DRAW"
        
        # Generar explicación
        explanation = self._generate_explanation(
            home_prob, draw_prob, away_prob, features
        )
        
        return PredictionResult(
            home_win_probability=home_prob,
            draw_probability=draw_prob,
            away_win_probability=away_prob,
            recommended_outcome=recommended,
            explanation=explanation
        )
    
    def _generate_explanation(
        self,
        home_prob: float,
        draw_prob: float,
        away_prob: float,
        features: MatchFeatures
    ) -> str:
        """
        Genera una explicación textual de la predicción.
        
        Args:
            home_prob: Probabilidad de victoria local
            draw_prob: Probabilidad de empate
            away_prob: Probabilidad de victoria visitante
            features: Features usadas en la predicción
            
        Returns:
            String con explicación de la predicción
        """
        if home_prob > away_prob and home_prob > draw_prob:
            reasons = []
            if features.home_win_rate > features.away_win_rate:
                reasons.append("mejor tasa de victorias")
            if features.home_goals_for_per_match > features.away_goals_for_per_match:
                reasons.append("mejor promedio de goles a favor")
            if features.home_goals_against_per_match < features.away_goals_against_per_match:
                reasons.append("mejor defensa")
            if features.h2h_home_win_rate > 0.5:
                reasons.append("historial favorable en enfrentamientos directos")
            
            reason_text = ", ".join(reasons) if reasons else "estadísticas generales"
            return (
                f"El equipo local tiene {reason_text} y la ventaja de jugar en casa. "
                f"Probabilidad de victoria local: {home_prob:.1%}"
            )
        
        elif away_prob > home_prob and away_prob > draw_prob:
            reasons = []
            if features.away_win_rate > features.home_win_rate:
                reasons.append("mejor tasa de victorias")
            if features.away_goals_for_per_match > features.home_goals_for_per_match:
                reasons.append("mejor promedio de goles a favor")
            if features.away_goals_against_per_match < features.home_goals_against_per_match:
                reasons.append("mejor defensa")
            if features.h2h_away_win_rate > 0.5:
                reasons.append("historial favorable en enfrentamientos directos")
            
            reason_text = ", ".join(reasons) if reasons else "estadísticas generales"
            return (
                f"El equipo visitante llega con {reason_text}. "
                f"Probabilidad de victoria visitante: {away_prob:.1%}"
            )
        
        else:
            return (
                f"Ambos equipos tienen estadísticas similares. "
                f"El modelo favorece un empate (probabilidad: {draw_prob:.1%}). "
                f"Las diferencias en win rate y goles son pequeñas."
            )

