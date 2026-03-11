"""
Tests para el servicio de betting summary.
"""
from app.services.betting_summary_service import (
    calculate_betting_summary,
    BettingSummary,
    poisson_probability,
    poisson_cumulative
)
from app.services.prediction_service import PredictionResult
from app.features.feature_builder import MatchFeatures


def test_poisson_probability():
    """Test de cálculo de probabilidad de Poisson."""
    # P(X=0) con lambda=1 debería ser e^-1 ≈ 0.368
    prob = poisson_probability(1.0, 0)
    assert abs(prob - 0.367879) < 0.001
    
    # P(X=1) con lambda=1 debería ser e^-1 ≈ 0.368
    prob = poisson_probability(1.0, 1)
    assert abs(prob - 0.367879) < 0.001


def test_poisson_cumulative():
    """Test de probabilidad acumulada de Poisson."""
    # P(X <= 2) con lambda=1
    cum = poisson_cumulative(1.0, 2)
    assert 0.9 < cum < 1.0  # Debería ser alto
    
    # P(X <= 0) con lambda=1
    cum = poisson_cumulative(1.0, 0)
    assert abs(cum - 0.367879) < 0.001


def test_calculate_betting_summary_double_chance():
    """Test que double chance se calcula correctamente."""
    prediction = PredictionResult(
        home_win_probability=0.5,
        draw_probability=0.3,
        away_win_probability=0.2,
        recommended_outcome="HOME",
        explanation="Test"
    )
    
    features = MatchFeatures()
    features.home_goals_for_per_match = 2.0
    features.away_goals_for_per_match = 1.5
    features.home_goals_against_per_match = 1.0
    features.away_goals_against_per_match = 1.2
    
    summary = calculate_betting_summary(prediction, features)
    
    # Verificar double chance
    assert abs(summary.double_chance_1x - 0.8) < 0.001  # 0.5 + 0.3
    assert abs(summary.double_chance_x2 - 0.5) < 0.001  # 0.3 + 0.2
    assert abs(summary.double_chance_12 - 0.7) < 0.001  # 0.5 + 0.2


def test_calculate_betting_summary_dnb():
    """Test que Draw No Bet se calcula correctamente."""
    prediction = PredictionResult(
        home_win_probability=0.6,
        draw_probability=0.2,
        away_win_probability=0.2,
        recommended_outcome="HOME",
        explanation="Test"
    )
    
    features = MatchFeatures()
    features.home_goals_for_per_match = 2.0
    features.away_goals_for_per_match = 1.0
    
    summary = calculate_betting_summary(prediction, features)
    
    # DNB debería renormalizar sin empate
    # P(Home) / (P(Home) + P(Away)) = 0.6 / 0.8 = 0.75
    assert abs(summary.dnb_home - 0.75) < 0.01
    assert abs(summary.dnb_away - 0.25) < 0.01


def test_calculate_betting_summary_over_under():
    """Test que Over/Under se calcula correctamente."""
    prediction = PredictionResult(
        home_win_probability=0.4,
        draw_probability=0.3,
        away_win_probability=0.3,
        recommended_outcome="DRAW",
        explanation="Test"
    )
    
    features = MatchFeatures()
    features.home_goals_for_per_match = 2.0
    features.away_goals_for_per_match = 1.5
    features.home_goals_against_per_match = 1.2
    features.away_goals_against_per_match = 1.0
    
    summary = calculate_betting_summary(prediction, features)
    
    # Verificar que Over/Under está en rango válido
    assert 0.0 <= summary.over_2_5 <= 1.0
    assert 0.0 <= summary.under_2_5 <= 1.0
    assert abs(summary.over_2_5 + summary.under_2_5 - 1.0) < 0.01
    assert summary.has_goals_data is True


def test_calculate_betting_summary_btts():
    """Test que BTTS se calcula correctamente."""
    prediction = PredictionResult(
        home_win_probability=0.5,
        draw_probability=0.3,
        away_win_probability=0.2,
        recommended_outcome="HOME",
        explanation="Test"
    )
    
    features = MatchFeatures()
    features.home_goals_for_per_match = 2.0
    features.away_goals_for_per_match = 1.5
    
    summary = calculate_betting_summary(prediction, features)
    
    # Verificar BTTS
    assert 0.0 <= summary.btts_yes <= 1.0
    assert 0.0 <= summary.btts_no <= 1.0
    assert abs(summary.btts_yes + summary.btts_no - 1.0) < 0.01


def test_calculate_betting_summary_no_goals_data():
    """Test que funciona cuando no hay datos de goles."""
    prediction = PredictionResult(
        home_win_probability=0.5,
        draw_probability=0.3,
        away_win_probability=0.2,
        recommended_outcome="HOME",
        explanation="Test"
    )
    
    features = MatchFeatures()
    # Sin datos de goles
    features.home_goals_for_per_match = 0.0
    features.away_goals_for_per_match = 0.0
    
    summary = calculate_betting_summary(prediction, features)
    
    # Double chance y DNB deberían funcionar siempre
    assert summary.double_chance_1x > 0
    assert summary.dnb_home > 0
    
    # Over/Under y BTTS pueden usar valores por defecto
    assert 0.0 <= summary.over_2_5 <= 1.0
