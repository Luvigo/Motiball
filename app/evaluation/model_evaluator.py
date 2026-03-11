"""
Módulo de evaluación básico para el modelo de predicción.

Este módulo proporciona funciones para evaluar el rendimiento del modelo
rule-based comparando predicciones con resultados reales.
"""
from typing import List, Dict, Any, Literal
from dataclasses import dataclass
from datetime import datetime


@dataclass
class PredictionRecord:
    """
    Registro de una predicción realizada.
    """
    home_team_id: int
    away_team_id: int
    league_id: int
    season: int
    match_date: datetime
    predicted_outcome: Literal["HOME", "DRAW", "AWAY"]
    home_win_probability: float
    draw_probability: float
    away_win_probability: float


@dataclass
class ActualResult:
    """
    Resultado real de un partido.
    """
    home_team_id: int
    away_team_id: int
    home_goals: int
    away_goals: int
    actual_outcome: Literal["HOME", "DRAW", "AWAY"]


@dataclass
class EvaluationMetrics:
    """
    Métricas de evaluación del modelo.
    """
    total_predictions: int
    correct_predictions: int
    accuracy: float  # Porcentaje de aciertos
    home_correct: int
    draw_correct: int
    away_correct: int
    home_total: int
    draw_total: int
    away_total: int
    home_precision: float
    draw_precision: float
    away_precision: float
    mean_probability_assigned: float  # Probabilidad promedio asignada a resultados correctos


def determine_outcome(home_goals: int, away_goals: int) -> Literal["HOME", "DRAW", "AWAY"]:
    """
    Determina el resultado de un partido basado en los goles.
    
    Args:
        home_goals: Goles del equipo local
        away_goals: Goles del equipo visitante
        
    Returns:
        "HOME", "DRAW" o "AWAY"
    """
    if home_goals > away_goals:
        return "HOME"
    elif away_goals > home_goals:
        return "AWAY"
    else:
        return "DRAW"


def evaluate_predictions(
    predictions: List[PredictionRecord],
    actual_results: List[ActualResult]
) -> EvaluationMetrics:
    """
    Evalúa un conjunto de predicciones comparándolas con resultados reales.
    
    Args:
        predictions: Lista de predicciones realizadas
        actual_results: Lista de resultados reales
        
    Returns:
        EvaluationMetrics con las métricas calculadas
    """
    # Crear un diccionario para buscar resultados reales rápidamente
    results_dict: Dict[tuple[int, int], ActualResult] = {}
    for result in actual_results:
        key = (result.home_team_id, result.away_team_id)
        results_dict[key] = result
    
    total = len(predictions)
    correct = 0
    home_correct = 0
    draw_correct = 0
    away_correct = 0
    home_total = 0
    draw_total = 0
    away_total = 0
    total_probability = 0.0
    
    for pred in predictions:
        key = (pred.home_team_id, pred.away_team_id)
        if key not in results_dict:
            continue  # No hay resultado real para esta predicción
        
        actual = results_dict[key]
        
        # Contar totales por tipo de resultado
        if actual.actual_outcome == "HOME":
            home_total += 1
        elif actual.actual_outcome == "DRAW":
            draw_total += 1
        else:
            away_total += 1
        
        # Verificar si la predicción fue correcta
        if pred.predicted_outcome == actual.actual_outcome:
            correct += 1
            
            # Contar aciertos por tipo
            if actual.actual_outcome == "HOME":
                home_correct += 1
                total_probability += pred.home_win_probability
            elif actual.actual_outcome == "DRAW":
                draw_correct += 1
                total_probability += pred.draw_probability
            else:
                away_correct += 1
                total_probability += pred.away_win_probability
    
    # Calcular métricas
    accuracy = (correct / total * 100.0) if total > 0 else 0.0
    home_precision = (home_correct / home_total * 100.0) if home_total > 0 else 0.0
    draw_precision = (draw_correct / draw_total * 100.0) if draw_total > 0 else 0.0
    away_precision = (away_correct / away_total * 100.0) if away_total > 0 else 0.0
    mean_probability = (total_probability / correct) if correct > 0 else 0.0
    
    return EvaluationMetrics(
        total_predictions=total,
        correct_predictions=correct,
        accuracy=accuracy,
        home_correct=home_correct,
        draw_correct=draw_correct,
        away_correct=away_correct,
        home_total=home_total,
        draw_total=draw_total,
        away_total=away_total,
        home_precision=home_precision,
        draw_precision=draw_precision,
        away_precision=away_precision,
        mean_probability_assigned=mean_probability
    )


def print_evaluation_report(metrics: EvaluationMetrics) -> str:
    """
    Genera un reporte de evaluación en formato texto.
    
    Args:
        metrics: Métricas de evaluación
        
    Returns:
        String con el reporte formateado
    """
    report = f"""
╔═══════════════════════════════════════════════════════════╗
║          REPORTE DE EVALUACIÓN DEL MODELO                 ║
╚═══════════════════════════════════════════════════════════╝

📊 MÉTRICAS GENERALES:
   • Total de predicciones: {metrics.total_predictions}
   • Predicciones correctas: {metrics.correct_predictions}
   • Precisión general: {metrics.accuracy:.2f}%

🎯 PRECISIÓN POR RESULTADO:
   • Victoria Local (HOME):
     - Total: {metrics.home_total}
     - Correctas: {metrics.home_correct}
     - Precisión: {metrics.home_precision:.2f}%
   
   • Empate (DRAW):
     - Total: {metrics.draw_total}
     - Correctas: {metrics.draw_correct}
     - Precisión: {metrics.draw_precision:.2f}%
   
   • Victoria Visitante (AWAY):
     - Total: {metrics.away_total}
     - Correctas: {metrics.away_correct}
     - Precisión: {metrics.away_precision:.2f}%

📈 CONFIANZA:
   • Probabilidad promedio asignada a resultados correctos: {metrics.mean_probability_assigned:.2%}

"""
    return report

