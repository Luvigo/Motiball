"""
Cliente para interactuar con la API de fútbol (API-Football en RapidAPI).
Encapsula todas las llamadas HTTP a la API externa.
"""
import requests
from typing import Dict, Any, Optional
from requests.exceptions import RequestException, Timeout


class FootballAPIError(Exception):
    """Excepción personalizada para errores de la API de fútbol."""
    
    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        endpoint: Optional[str] = None
    ):
        self.message = message
        self.status_code = status_code
        self.endpoint = endpoint
        super().__init__(self.message)


class FootballAPIClient:
    """
    Cliente para consumir la API de fútbol de RapidAPI.
    
    Maneja autenticación, headers y métodos para obtener:
    - Partidos próximos
    - Estadísticas de equipos
    - Head-to-head
    - Fixtures de equipos
    - Lesiones (si está disponible)
    """
    
    def __init__(self, base_url: str, api_key: str, api_host: str):
        """
        Inicializa el cliente de API.
        
        Args:
            base_url: URL base de la API (ej: "https://api-football-v1.p.rapidapi.com/v3")
            api_key: API key de RapidAPI
            api_host: Host de RapidAPI (ej: "api-football-v1.p.rapidapi.com")
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.api_host = api_host
        self.headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": self.api_host
        }
        self.timeout = 30  # segundos
    
    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Realiza una petición HTTP a la API.
        
        Args:
            endpoint: Endpoint relativo (ej: "/fixtures")
            params: Parámetros de query string
            
        Returns:
            JSON parseado como dict
            
        Raises:
            FootballAPIError: Si hay error en la petición o respuesta
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.get(
                url,
                headers=self.headers,
                params=params,
                timeout=self.timeout
            )
            
            # Verificar código de estado
            if not response.ok:
                raise FootballAPIError(
                    message=f"API error: {response.status_code} - {response.text}",
                    status_code=response.status_code,
                    endpoint=endpoint
                )
            
            return response.json()
            
        except Timeout:
            raise FootballAPIError(
                message=f"Timeout al conectar con la API en {endpoint}",
                endpoint=endpoint
            )
        except RequestException as e:
            raise FootballAPIError(
                message=f"Error de red: {str(e)}",
                endpoint=endpoint
            )
        except ValueError as e:
            raise FootballAPIError(
                message=f"Error al parsear JSON: {str(e)}",
                endpoint=endpoint
            )
    
    def get_upcoming_matches(
        self,
        league_id: int,
        date: str
    ) -> Dict[str, Any]:
        """
        Obtiene partidos próximos de una liga en una fecha específica.
        
        Args:
            league_id: ID de la liga
            date: Fecha en formato "YYYY-MM-DD"
            
        Returns:
            Dict con la respuesta de la API
        """
        endpoint = "/fixtures"
        params = {
            "league": league_id,
            "date": date
        }
        return self._make_request(endpoint, params)
    
    def get_team_stats(
        self,
        team_id: int,
        season: int
    ) -> Dict[str, Any]:
        """
        Obtiene estadísticas de un equipo en una temporada.
        
        Args:
            team_id: ID del equipo
            season: Año de la temporada (ej: 2024)
            
        Returns:
            Dict con estadísticas del equipo
        """
        endpoint = "/teams/statistics"
        params = {
            "team": team_id,
            "season": season
        }
        return self._make_request(endpoint, params)
    
    def get_head_to_head(
        self,
        team1_id: int,
        team2_id: int
    ) -> Dict[str, Any]:
        """
        Obtiene información de enfrentamientos directos entre dos equipos.
        
        Args:
            team1_id: ID del primer equipo
            team2_id: ID del segundo equipo
            
        Returns:
            Dict con información head-to-head
        """
        endpoint = "/fixtures/headtohead"
        params = {
            "h2h": f"{team1_id}-{team2_id}"
        }
        return self._make_request(endpoint, params)
    
    def get_team_fixtures(
        self,
        team_id: int,
        season: int,
        next_n: int = 5
    ) -> Dict[str, Any]:
        """
        Obtiene los próximos N partidos de un equipo.
        
        Args:
            team_id: ID del equipo
            season: Año de la temporada
            next_n: Número de partidos a obtener (por defecto 5)
            
        Returns:
            Dict con los fixtures del equipo
        """
        endpoint = "/fixtures"
        params = {
            "team": team_id,
            "season": season,
            "next": next_n
        }
        return self._make_request(endpoint, params)
    
    def get_injuries(
        self,
        team_id: int,
        season: int
    ) -> Dict[str, Any]:
        """
        Obtiene información de lesiones de un equipo.
        
        NOTA: Este endpoint puede no estar disponible en todas las versiones
        de la API. Si no está disponible, devolverá un mensaje indicándolo.
        
        Args:
            team_id: ID del equipo
            season: Año de la temporada
            
        Returns:
            Dict con información de lesiones o mensaje de no disponible
        """
        # TODO: Verificar si el endpoint de lesiones está disponible en la API
        # Por ahora intentamos con el endpoint estándar de injuries
        endpoint = "/injuries"
        params = {
            "team": team_id,
            "season": season
        }
        
        try:
            return self._make_request(endpoint, params)
        except FootballAPIError as e:
            if e.status_code == 404:
                return {
                    "message": "Endpoint de lesiones no disponible en esta versión de la API",
                    "team_id": team_id,
                    "season": season
                }
            raise

