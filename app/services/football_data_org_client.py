"""
Cliente alternativo para Football-Data.org API.

Esta es una alternativa gratuita a API-Football que no requiere aprobación.
Registro: https://www.football-data.org/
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


class FootballDataOrgClient:
    """
    Cliente para consumir la API de Football-Data.org.
    
    Esta API es gratuita y no requiere aprobación.
    Registro: https://www.football-data.org/
    
    Límites del plan gratuito:
    - 10 llamadas por minuto
    - Cobertura de ligas principales europeas
    """
    
    def __init__(self, api_key: str):
        """
        Inicializa el cliente de API.
        
        Args:
            api_key: API key de Football-Data.org (obtener en su sitio web)
        """
        self.base_url = "https://api.football-data.org/v4"
        self.api_key = api_key
        self.headers = {
            "X-Auth-Token": self.api_key,
            "Content-Type": "application/json"
        }
        self.timeout = 30
    
    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Realiza una petición HTTP a la API.
        
        Args:
            endpoint: Endpoint relativo (ej: "/matches")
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
        competition_code: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Obtiene partidos próximos de una competencia.
        
        Args:
            competition_code: Código de la competencia (ej: "PL" para Premier League)
            date_from: Fecha desde (YYYY-MM-DD)
            date_to: Fecha hasta (YYYY-MM-DD)
            
        Returns:
            Dict con la respuesta de la API
            
        Nota: Football-Data.org usa códigos de competencia:
        - PL: Premier League
        - PD: La Liga
        - BL1: Bundesliga
        - SA: Serie A
        - FL1: Ligue 1
        """
        endpoint = f"/competitions/{competition_code}/matches"
        params = {}
        
        if date_from:
            params["dateFrom"] = date_from
        if date_to:
            params["dateTo"] = date_to
        
        return self._make_request(endpoint, params)
    
    def get_team_info(self, team_id: int) -> Dict[str, Any]:
        """
        Obtiene información de un equipo.
        
        Args:
            team_id: ID del equipo
            
        Returns:
            Dict con información del equipo
        """
        endpoint = f"/teams/{team_id}"
        return self._make_request(endpoint)
    
    def get_team_matches(
        self,
        team_id: int,
        limit: int = 10,
        status: str = "SCHEDULED"
    ) -> Dict[str, Any]:
        """
        Obtiene partidos de un equipo.
        
        Args:
            team_id: ID del equipo
            limit: Número de partidos a obtener
            status: Estado de los partidos (SCHEDULED, FINISHED, etc.)
            
        Returns:
            Dict con los partidos del equipo
        """
        endpoint = f"/teams/{team_id}/matches"
        params = {
            "limit": limit,
            "status": status
        }
        return self._make_request(endpoint, params)
    
    def get_competitions(self) -> Dict[str, Any]:
        """
        Obtiene lista de competencias disponibles.
        
        Returns:
            Dict con lista de competencias
        """
        endpoint = "/competitions"
        return self._make_request(endpoint)
    
    def get_standings(self, competition_code: str) -> Dict[str, Any]:
        """
        Obtiene la tabla de posiciones de una competencia.
        
        Args:
            competition_code: Código de la competencia
            
        Returns:
            Dict con la tabla de posiciones
        """
        endpoint = f"/competitions/{competition_code}/standings"
        return self._make_request(endpoint)
    
    def get_team_stats_from_standings(
        self,
        team_id: int,
        competition_code: str
    ) -> Dict[str, Any]:
        """
        Obtiene estadísticas de un equipo desde la tabla de posiciones.
        
        Football-Data.org no tiene endpoint de estadísticas detalladas,
        pero podemos obtener datos básicos desde la tabla de posiciones.
        
        Args:
            team_id: ID del equipo
            competition_code: Código de la competencia
            
        Returns:
            Dict con estadísticas básicas del equipo
        """
        try:
            standings = self.get_standings(competition_code)
        except FootballAPIError:
            # Si no se puede obtener la tabla, retornar estructura básica
            standings = {}
        
        # Obtener temporada
        season_str = "2024"
        if standings.get("season"):
            start_date = standings.get("season", {}).get("startDate", "")
            if start_date:
                try:
                    season_str = start_date[:4]
                except:
                    pass
        
        # Buscar el equipo en la tabla
        standings_list = standings.get("standings", [])
        if not isinstance(standings_list, list):
            standings_list = []
        
        for standing in standings_list:
            if standing.get("type") == "TOTAL":
                table = standing.get("table", [])
                if not isinstance(table, list):
                    continue
                    
                for team_standing in table:
                    team_data = team_standing.get("team", {})
                    if team_data.get("id") == team_id:
                        # Construir respuesta compatible
                        return {
                            "response": {
                                "team": team_data,
                                "league": {
                                    "id": None,
                                    "season": int(season_str) if season_str.isdigit() else 2024
                                },
                                "fixtures": {
                                    "played": {"total": team_standing.get("playedGames", 0)},
                                    "wins": {"total": team_standing.get("won", 0)},
                                    "draws": {"total": team_standing.get("draw", 0)},
                                    "loses": {"total": team_standing.get("lost", 0)}
                                },
                                "goals": {
                                    "for": {"total": {"total": team_standing.get("goalsFor", 0)}},
                                    "against": {"total": {"total": team_standing.get("goalsAgainst", 0)}}
                                }
                            }
                        }
        
        # Si no se encuentra, retornar estructura vacía con valores por defecto
        return {
            "response": {
                "team": {"id": team_id, "name": "Unknown"},
                "league": {"id": None, "season": int(season_str) if season_str.isdigit() else 2024},
                "fixtures": {"played": {"total": 0}, "wins": {"total": 0}, "draws": {"total": 0}, "loses": {"total": 0}},
                "goals": {"for": {"total": {"total": 0}}, "against": {"total": {"total": 0}}}
            }
        }
    
    def get_head_to_head(
        self,
        team1_id: int,
        team2_id: int
    ) -> Dict[str, Any]:
        """
        Obtiene partidos históricos entre dos equipos.
        
        Args:
            team1_id: ID del primer equipo
            team2_id: ID del segundo equipo
            
        Returns:
            Dict con partidos históricos entre ambos equipos
        """
        try:
            # Obtener partidos del equipo 1
            matches1 = self.get_team_matches(team1_id, limit=50, status="FINISHED")
        except FootballAPIError:
            # Si falla, retornar lista vacía
            return {"response": []}
        
        # Filtrar solo partidos contra el equipo 2
        h2h_matches = []
        matches_list = matches1.get("matches", [])
        if not isinstance(matches_list, list):
            matches_list = []
        
        for match in matches_list:
            home_team = match.get("homeTeam", {})
            away_team = match.get("awayTeam", {})
            
            if not isinstance(home_team, dict) or not isinstance(away_team, dict):
                continue
            
            if (home_team.get("id") == team2_id or away_team.get("id") == team2_id):
                h2h_matches.append(match)
        
        # Adaptar a formato esperado
        adapted_matches = []
        for match in h2h_matches:
            try:
                home_team = match.get("homeTeam", {})
                away_team = match.get("awayTeam", {})
                score = match.get("score", {})
                fulltime = score.get("fullTime", {}) if score else {}
                
                adapted_match = {
                    "fixture": {"id": match.get("id")},
                    "teams": {
                        "home": {"id": home_team.get("id"), "name": home_team.get("name", "")},
                        "away": {"id": away_team.get("id"), "name": away_team.get("name", "")}
                    },
                    "score": {
                        "fulltime": {
                            "home": fulltime.get("home"),
                            "away": fulltime.get("away")
                        }
                    }
                }
                adapted_matches.append(adapted_match)
            except Exception:
                # Si hay error parseando un partido, continuar con el siguiente
                continue
        
        return {"response": adapted_matches}


# Mapeo de IDs de liga comunes a códigos de Football-Data.org
LEAGUE_CODE_MAP = {
    39: "PL",   # Premier League
    140: "PD",  # La Liga
    78: "BL1",  # Bundesliga
    135: "SA",  # Serie A
    61: "FL1",  # Ligue 1
}

