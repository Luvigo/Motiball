"""
Router para healthcheck de la aplicación.
"""
from fastapi import APIRouter, Depends
from app.config import Settings
from app.dependencies import get_settings

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check(settings: Settings = Depends(get_settings)) -> dict:
    """
    Endpoint de healthcheck.
    
    Returns:
        Dict con status, nombre de la app y versión
    """
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }

