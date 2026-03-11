"""
Tests básicos para el módulo de evaluación.
"""
from datetime import datetime
from app.evaluation.model_evaluator import (
    PredictionRecord,
    ActualResult,
    evaluate_predictions,
    determine_outcome,
    print_evaluation_report
)


def test_determine_outcome():
    """Prueba la función determine_outcome."""
    assert determine_outcome(2, 1) == "HOME"
    assert determine_outcome(1, 2) == "AWAY"
    assert determine_outcome(1, 1) == "DRAW"
    assert determine_outcome(0, 0) == "DRAW"


def test_evaluate_predictions():
    """Prueba la evaluación de predicciones."""
    # Crear predicciones de ejemplo
    predictions = [
        PredictionRecord(
            home_team_id=1,
            away_team_id=2,
            league_id=10,
            season=2024,
            match_date=datetime(2024, 12, 1),
            predicted_outcome="HOME",
            home_win_probability=0.6,
            draw_probability=0.2,
            away_win_probability=0.2
        ),
        PredictionRecord(
            home_team_id=3,
            away_team_id=4,
            league_id=10,
            season=2024,
            match_date=datetime(2024, 12, 2),
            predicted_outcome="DRAW",
            home_win_probability=0.3,
            draw_probability=0.5,
            away_win_probability=0.2
        ),
        PredictionRecord(
            home_team_id=5,
            away_team_id=6,
            league_id=10,
            season=2024,
            match_date=datetime(2024, 12, 3),
            predicted_outcome="AWAY",
            home_win_probability=0.2,
            draw_probability=0.3,
            away_win_probability=0.5
        ),
    ]
    
    # Crear resultados reales
    actual_results = [
        ActualResult(
            home_team_id=1,
            away_team_id=2,
            home_goals=2,
            away_goals=1,
            actual_outcome="HOME"
        ),
        ActualResult(
            home_team_id=3,
            away_team_id=4,
            home_goals=1,
            away_goals=1,
            actual_outcome="DRAW"
        ),
        ActualResult(
            home_team_id=5,
            away_team_id=6,
            home_goals=0,
            away_goals=2,
            actual_outcome="AWAY"
        ),
    ]
    
    # Evaluar
    metrics = evaluate_predictions(predictions, actual_results)
    
    # Verificar métricas
    assert metrics.total_predictions == 3
    assert metrics.correct_predictions == 3
    assert metrics.accuracy == 100.0
    assert metrics.home_correct == 1
    assert metrics.draw_correct == 1
    assert metrics.away_correct == 1


def test_evaluate_predictions_partial():
    """Prueba evaluación con algunas predicciones incorrectas."""
    predictions = [
        PredictionRecord(
            home_team_id=1,
            away_team_id=2,
            league_id=10,
            season=2024,
            match_date=datetime(2024, 12, 1),
            predicted_outcome="HOME",
            home_win_probability=0.6,
            draw_probability=0.2,
            away_win_probability=0.2
        ),
        PredictionRecord(
            home_team_id=3,
            away_team_id=4,
            league_id=10,
            season=2024,
            match_date=datetime(2024, 12, 2),
            predicted_outcome="HOME",  # Predicción incorrecta
            home_win_probability=0.7,
            draw_probability=0.2,
            away_win_probability=0.1
        ),
    ]
    
    actual_results = [
        ActualResult(
            home_team_id=1,
            away_team_id=2,
            home_goals=2,
            away_goals=1,
            actual_outcome="HOME"
        ),
        ActualResult(
            home_team_id=3,
            away_team_id=4,
            home_goals=0,
            away_goals=1,
            actual_outcome="AWAY"  # Resultado real diferente
        ),
    ]
    
    metrics = evaluate_predictions(predictions, actual_results)
    
    assert metrics.total_predictions == 2
    assert metrics.correct_predictions == 1
    assert metrics.accuracy == 50.0


def test_print_evaluation_report():
    """Prueba que el reporte se genera correctamente."""
    from app.evaluation.model_evaluator import EvaluationMetrics
    
    metrics = EvaluationMetrics(
        total_predictions=10,
        correct_predictions=7,
        accuracy=70.0,
        home_correct=3,
        draw_correct=2,
        away_correct=2,
        home_total=5,
        draw_total=3,
        away_total=2,
        home_precision=60.0,
        draw_precision=66.67,
        away_precision=100.0,
        mean_probability_assigned=0.65
    )
    
    report = print_evaluation_report(metrics)
    
    assert "70.00%" in report
    assert "10" in report
    assert "7" in report

