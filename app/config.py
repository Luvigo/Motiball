"""
Configuración de la aplicación usando Pydantic Settings.
Lee variables de entorno desde un archivo .env
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configuración de la aplicación cargada desde variables de entorno."""
    
    # API de Fútbol - API-Football (RapidAPI)
    FOOTBALL_API_KEY: str = ""
    FOOTBALL_API_HOST: str = "api-football-v1.p.rapidapi.com"
    FOOTBALL_API_BASE_URL: str = "https://api-football-v1.p.rapidapi.com/v3"
    
    # API Alternativa - Football-Data.org
    FOOTBALL_DATA_ORG_API_KEY: Optional[str] = None
    
    # Selección de API a usar
    # Valores: "api-football" o "football-data-org"
    API_PROVIDER: str = "api-football"
    
    # App
    APP_ENV: str = "dev"
    APP_NAME: str = "Futbol Predictor"
    APP_VERSION: str = "0.1.0"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Instancia global de configuración
settings = Settings()

