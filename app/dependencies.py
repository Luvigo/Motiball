"""
Dependencias de FastAPI para inyección de servicios.
"""
from functools import lru_cache
from typing import Optional, Union
from fastapi import Depends

from app.config import Settings, settings
from app.services.football_api_client import FootballAPIClient
from app.services.football_data_org_client import FootballDataOrgClient
from app.services.cache import InMemoryCache


@lru_cache()
def get_settings() -> Settings:
    """
    Obtiene la instancia de configuración (singleton).
    """
    return settings


def get_football_api_client(
    config: Settings = Depends(get_settings)
) -> Union[FootballAPIClient, FootballDataOrgClient]:
    """
    Crea y retorna una instancia del cliente de API de fútbol.
    Soporta múltiples proveedores según la configuración.
    """
    if config.API_PROVIDER == "football-data-org":
        if not config.FOOTBALL_DATA_ORG_API_KEY:
            raise ValueError(
                "FOOTBALL_DATA_ORG_API_KEY no configurada. "
                "Añádela en el archivo .env"
            )
        return FootballDataOrgClient(config.FOOTBALL_DATA_ORG_API_KEY)
    else:
        # Por defecto usa API-Football (RapidAPI)
        return FootballAPIClient(
            base_url=config.FOOTBALL_API_BASE_URL,
            api_key=config.FOOTBALL_API_KEY,
            api_host=config.FOOTBALL_API_HOST
        )


# Instancia global de caché (singleton)
_cache_instance: Optional[InMemoryCache] = None


def get_cache() -> InMemoryCache:
    """
    Obtiene la instancia de caché en memoria (singleton).
    """
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = InMemoryCache()
    return _cache_instance

