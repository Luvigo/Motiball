"""
Ejemplo de uso del módulo de evaluación del modelo.

Este script muestra cómo usar el módulo de evaluación para medir
el rendimiento del modelo de predicción con datos históricos.
"""
from datetime import datetime
from app.evaluation.model_evaluator import (
    PredictionRecord,
    ActualResult,
    evaluate_predictions,
    print_evaluation_report
)


def main():
    """
    Ejemplo de evaluación del modelo con datos ficticios.
    """
    # Simular predicciones realizadas por el modelo
    predictions = [
        PredictionRecord(
            home_team_id=50,
            away_team_id=49,
            league_id=39,
            season=2024,
            match_date=datetime(2024, 12, 1),
            predicted_outcome="HOME",
            home_win_probability=0.55,
            draw_probability=0.25,
            away_win_probability=0.20
        ),
        PredictionRecord(
            home_team_id=33,
            away_team_id=34,
            league_id=39,
            season=2024,
            match_date=datetime(2024, 12, 2),
            predicted_outcome="DRAW",
            home_win_probability=0.30,
            draw_probability=0.40,
            away_win_probability=0.30
        ),
        PredictionRecord(
            home_team_id=42,
            away_team_id=40,
            league_id=39,
            season=2024,
            match_date=datetime(2024, 12, 3),
            predicted_outcome="AWAY",
            home_win_probability=0.25,
            draw_probability=0.25,
            away_win_probability=0.50
        ),
    ]
    
    # Simular resultados reales de los partidos
    actual_results = [
        ActualResult(
            home_team_id=50,
            away_team_id=49,
            home_goals=2,
            away_goals=1,
            actual_outcome="HOME"
        ),
        ActualResult(
            home_team_id=33,
            away_team_id=34,
            home_goals=1,
            away_goals=1,
            actual_outcome="DRAW"
        ),
        ActualResult(
            home_team_id=42,
            away_team_id=40,
            home_goals=0,
            away_goals=2,
            actual_outcome="AWAY"
        ),
    ]
    
    # Evaluar las predicciones
    metrics = evaluate_predictions(predictions, actual_results)
    
    # Imprimir reporte
    print(print_evaluation_report(metrics))


if __name__ == "__main__":
    main()

