"""
Router para endpoints de predicción de partidos.
"""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime

from app.dependencies import get_football_api_client, get_cache
from app.services.football_api_client import FootballAPIClient, FootballAPIError
from app.services.football_data_org_client import FootballDataOrgClient
from app.services.cache import InMemoryCache
from app.models.dto import MatchPredictionRequest, MatchPredictionResponse
from app.features.feature_builder import build_match_features
from app.services.prediction_service import RuleBasedPredictor
from app.services.betting_summary_service import calculate_betting_summary, BettingSummary
from app.utils.logger import app_logger
from app.utils.output_printer import print_prediction_result
from app.utils.api_adapter import get_league_code_from_id
from app.config import settings

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("/predict", response_model=MatchPredictionResponse)
async def predict_match(
    request: MatchPredictionRequest,
    api_client = Depends(get_football_api_client),
    cache: InMemoryCache = Depends(get_cache)
) -> MatchPredictionResponse:
    """
    Predice el resultado de un partido (1X2) usando un modelo basado en reglas.
    
    Este endpoint:
    1. Obtiene estadísticas de ambos equipos desde la API
    2. Obtiene datos de head-to-head
    3. Construye un vector de features
    4. Calcula probabilidades usando un modelo rule-based simple
    5. Devuelve las probabilidades y una explicación
    
    Args:
        request: Datos del partido a predecir
        api_client: Cliente de API inyectado
        cache: Caché inyectado
        
    Returns:
        MatchPredictionResponse con probabilidades 1X2 y explicación
        
    Raises:
        HTTPException: Si hay error al obtener datos de la API
    """
    app_logger.info(
        f"Predicción solicitada: {request.home_team_id} vs {request.away_team_id} "
        f"(Liga {request.league_id}, Temporada {request.season})"
    )
    
    try:
        # Detectar tipo de cliente
        is_football_data_org = isinstance(api_client, FootballDataOrgClient)
        
        # Obtener estadísticas del equipo local
        home_stats_cache_key = f"team-stats:{request.home_team_id}:{request.season}:{request.league_id}"
        home_team_stats = cache.get(home_stats_cache_key)
        
        if home_team_stats is None:
            if is_football_data_org:
                league_code = get_league_code_from_id(request.league_id)
                if not league_code:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Liga ID {request.league_id} no soportada. "
                               f"Ligas soportadas: 39/2021 (PL), 140/2014 (PD), 78/2002 (BL1), "
                               f"135/2019 (SA), 61/2015 (FL1), 2/2001 (CL), 3/2000 (EL), 848/2013 (CLI)"
                    )
                home_team_stats = api_client.get_team_stats_from_standings(
                    request.home_team_id,
                    league_code
                )
            else:
                home_team_stats = api_client.get_team_stats(
                    request.home_team_id,
                    request.season
                )
            cache.set(home_stats_cache_key, home_team_stats)
        
        # Obtener estadísticas del equipo visitante
        away_stats_cache_key = f"team-stats:{request.away_team_id}:{request.season}:{request.league_id}"
        away_team_stats = cache.get(away_stats_cache_key)
        
        if away_team_stats is None:
            if is_football_data_org:
                league_code = get_league_code_from_id(request.league_id)
                away_team_stats = api_client.get_team_stats_from_standings(
                    request.away_team_id,
                    league_code
                )
            else:
                away_team_stats = api_client.get_team_stats(
                    request.away_team_id,
                    request.season
                )
            cache.set(away_stats_cache_key, away_team_stats)
        
        # Obtener head-to-head
        h2h_cache_key = f"h2h:{min(request.home_team_id, request.away_team_id)}:{max(request.home_team_id, request.away_team_id)}"
        h2h_data = cache.get(h2h_cache_key)
        
        if h2h_data is None:
            h2h_data = api_client.get_head_to_head(
                request.home_team_id,
                request.away_team_id
            )
            cache.set(h2h_cache_key, h2h_data)
        
        # (Opcional) Obtener partidos recientes para calcular forma
        # Por ahora los dejamos como None, pero se pueden obtener si se desea
        home_recent_matches = None
        away_recent_matches = None
        
        # Intentar obtener partidos recientes si están disponibles
        try:
            home_recent_cache_key = f"team-fixtures:{request.home_team_id}:{request.season}:5"
            home_recent_matches = cache.get(home_recent_cache_key)
            if home_recent_matches is None:
                if is_football_data_org:
                    home_recent_matches = api_client.get_team_matches(
                        request.home_team_id,
                        limit=5,
                        status="FINISHED"
                    )
                    # Adaptar formato
                    from app.utils.api_adapter import adapt_football_data_org_team_fixtures
                    home_recent_matches = adapt_football_data_org_team_fixtures(home_recent_matches, request.home_team_id)
                else:
                    home_recent_matches = api_client.get_team_fixtures(
                        request.home_team_id,
                        request.season,
                        next_n=5
                    )
                cache.set(home_recent_cache_key, home_recent_matches)
        except (FootballAPIError, Exception):
            # Si falla, continuamos sin forma reciente
            home_recent_matches = None
        
        try:
            away_recent_cache_key = f"team-fixtures:{request.away_team_id}:{request.season}:5"
            away_recent_matches = cache.get(away_recent_cache_key)
            if away_recent_matches is None:
                if is_football_data_org:
                    away_recent_matches = api_client.get_team_matches(
                        request.away_team_id,
                        limit=5,
                        status="FINISHED"
                    )
                    # Adaptar formato
                    from app.utils.api_adapter import adapt_football_data_org_team_fixtures
                    away_recent_matches = adapt_football_data_org_team_fixtures(away_recent_matches, request.away_team_id)
                else:
                    away_recent_matches = api_client.get_team_fixtures(
                        request.away_team_id,
                        request.season,
                        next_n=5
                    )
                cache.set(away_recent_cache_key, away_recent_matches)
        except (FootballAPIError, Exception):
            # Si falla, continuamos sin forma reciente
            away_recent_matches = None
        
        # Extraer IDs de los equipos desde las estadísticas (por si acaso)
        # Usamos los IDs del request, pero podríamos extraerlos de las stats también
        home_id = request.home_team_id
        away_id = request.away_team_id
        
        # Construir features usando parser robusto
        features = build_match_features(
            home_team_stats=home_team_stats,
            away_team_stats=away_team_stats,
            h2h_data=h2h_data,
            home_team_id=home_id,
            away_team_id=away_id,
            league_id=request.league_id,
            season=request.season,
            is_football_data_org=is_football_data_org,
            api_client=api_client,
            home_recent_matches=home_recent_matches,
            away_recent_matches=away_recent_matches
        )
        
        # Realizar predicción
        predictor = RuleBasedPredictor()
        prediction = predictor.predict(features)
        
        # Calcular resumen de apuestas
        betting_summary = calculate_betting_summary(prediction, features)
        
        # Verificar si hay datos insuficientes y actualizar explicación
        explanation = prediction.explanation
        if features.data_source_home == "no_data" or features.data_source_away == "no_data":
            explanation += " Datos estadísticos insuficientes; predicción basada en información limitada."
        
        # Construir respuesta
        from app.models.dto import BettingSummaryDTO
        betting_summary_dto = BettingSummaryDTO(**betting_summary.to_dict())
        
        response = MatchPredictionResponse(
            home_team_id=request.home_team_id,
            away_team_id=request.away_team_id,
            league_id=request.league_id,
            season=request.season,
            home_win_probability=prediction.home_win_probability,
            draw_probability=prediction.draw_probability,
            away_win_probability=prediction.away_win_probability,
            recommended_outcome=prediction.recommended_outcome,
            explanation=explanation,
            features=features.to_dict(),  # Incluir features para debugging
            betting_summary=betting_summary_dto
        )
        
        # Imprimir resultado en terminal
        print_prediction_result(
            {
                "recommended_outcome": prediction.recommended_outcome,
                "home_win_probability": prediction.home_win_probability,
                "draw_probability": prediction.draw_probability,
                "away_win_probability": prediction.away_win_probability,
                "explanation": explanation,
                "features": features.to_dict(),
                "betting_summary": betting_summary.to_dict()
            },
            {
                "home_team_id": request.home_team_id,
                "away_team_id": request.away_team_id,
                "league_id": request.league_id,
                "season": request.season,
                "match_date": request.match_date.isoformat() if isinstance(request.match_date, datetime) else str(request.match_date)
            }
        )
        
        # También loggear
        app_logger.info(
            f"Predicción completada: {prediction.recommended_outcome} "
            f"(HOME: {prediction.home_win_probability:.2%}, "
            f"DRAW: {prediction.draw_probability:.2%}, "
            f"AWAY: {prediction.away_win_probability:.2%})"
        )
        
        return response
        
    except FootballAPIError as e:
        app_logger.error(
            f"Error de API al obtener datos: {e.message} "
            f"(Status: {e.status_code}, Endpoint: {e.endpoint})"
        )
        raise HTTPException(
            status_code=e.status_code or 502,
            detail=f"Error al obtener datos de la API: {e.message}"
        )
    except HTTPException:
        # Re-lanzar HTTPExceptions sin modificar
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        app_logger.exception(f"Error inesperado al procesar predicción: {str(e)}")
        app_logger.error(f"Traceback completo:\n{error_trace}")
        raise HTTPException(
            status_code=500,
            detail=f"Error interno al procesar la predicción: {str(e)}"
        )

