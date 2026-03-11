# Futbol Predictor

API backend para análisis y predicción de partidos de fútbol construida con FastAPI.

## 🎯 Descripción

Este proyecto es la base de un sistema que en el futuro permitirá:
- Analizar partidos de fútbol
- Predecir probabilidades 1X2 (Victoria Local / Empate / Victoria Visitante)

**Estado actual:** El proyecto incluye:
- ✅ Estructura limpia del proyecto
- ✅ Conexión a API de fútbol (API-Football en RapidAPI)
- ✅ Sistema de configuración con variables de entorno
- ✅ Servicios para obtener datos de partidos, equipos, estadísticas, head-to-head
- ✅ Caché simple en memoria
- ✅ **Modelo de predicción basado en reglas (rule-based)**
- ✅ **Sistema de evaluación del modelo**
- ✅ **Features extensibles para futuros modelos ML**

## 📁 Estructura del Proyecto

```
futbol-predictor/
├── app/
│   ├── __init__.py
│   ├── main.py              # Aplicación FastAPI principal
│   ├── config.py            # Configuración con variables de entorno
│   ├── dependencies.py      # Dependencias de FastAPI (inyección)
│   ├── features/
│   │   ├── __init__.py
│   │   └── feature_builder.py  # Construcción de features numéricas
│   ├── evaluation/
│   │   ├── __init__.py
│   │   └── model_evaluator.py  # Evaluación del modelo
│   ├── models/
│   │   ├── __init__.py
│   │   └── dto.py           # Data Transfer Objects (Pydantic)
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── healthcheck.py   # Endpoint de healthcheck
│   │   ├── matches.py       # Endpoints de partidos
│   │   ├── teams.py         # Endpoints de equipos
│   │   └── predictions.py  # Endpoints de predicción
│   ├── services/
│   │   ├── __init__.py
│   │   ├── football_api_client.py  # Cliente para API de fútbol
│   │   ├── cache.py                # Caché en memoria
│   │   └── prediction_service.py   # Servicio de predicción rule-based
│   └── utils/
│       ├── __init__.py
│       └── logger.py         # Utilidades de logging
├── tests/
│   ├── __init__.py
│   ├── test_healthcheck.py
│   ├── test_matches_router.py
│   ├── test_predictions_router.py
│   └── test_evaluation.py
├── .env.example             # Ejemplo de variables de entorno
├── requirements.txt         # Dependencias Python
└── README.md
```

## 🚀 Instalación

### 1. Clonar o crear el proyecto

```bash
cd futbol-predictor
```

### 2. Crear entorno virtual (recomendado)

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo `.env.example` a `.env` y completa tus credenciales:

```bash
cp .env.example .env
```

Edita `.env` y añade tu API key de RapidAPI:

```env
FOOTBALL_API_KEY=tu_api_key_real_aqui
FOOTBALL_API_HOST=api-football-v1.p.rapidapi.com
FOOTBALL_API_BASE_URL=https://api-football-v1.p.rapidapi.com/v3
```

**Obtener API Key:**
1. Regístrate en [RapidAPI](https://rapidapi.com/)
2. Suscríbete a [API-Football](https://rapidapi.com/api-sports/api/api-football)
3. Copia tu API key desde el dashboard

## ▶️ Ejecución

### Modo desarrollo (con auto-reload)

```bash
uvicorn app.main:app --reload
```

La API estará disponible en: `http://localhost:8000`

### Documentación interactiva

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 📡 Endpoints Disponibles

### Healthcheck

- `GET /health` - Estado de la aplicación

### Partidos

- `GET /matches/upcoming?league_id={id}&date={YYYY-MM-DD}` - Partidos próximos
- `GET /matches/head-to-head?team1_id={id}&team2_id={id}` - Enfrentamientos directos

### Equipos

- `GET /teams/{team_id}/stats?season={año}` - Estadísticas del equipo
- `GET /teams/{team_id}/fixtures?season={año}&next_n={n}` - Próximos partidos del equipo

### Predicciones

- `POST /predictions/predict` - Predice el resultado de un partido (1X2)

  Body:
  ```json
  {
    "home_team_id": 50,
    "away_team_id": 49,
    "league_id": 39,
    "season": 2024,
    "match_date": "2024-12-01T20:00:00Z"
  }
  ```

  Response:
  ```json
  {
    "home_team_id": 50,
    "away_team_id": 49,
    "league_id": 39,
    "season": 2024,
    "home_win_probability": 0.45,
    "draw_probability": 0.25,
    "away_win_probability": 0.30,
    "recommended_outcome": "HOME",
    "explanation": "El equipo local tiene mejor tasa de victorias...",
    "features": { ... }
  }
  ```

## 🧪 Tests

Ejecutar tests:

```bash
pytest
```

Ejecutar tests con cobertura:

```bash
pytest --cov=app tests/
```

## 🔧 Características Implementadas

### ✅ Configuración
- Variables de entorno con Pydantic Settings
- Configuración centralizada en `config.py`

### ✅ Cliente de API
- Cliente HTTP para API-Football
- Manejo de errores personalizado
- Headers de autenticación automáticos

### ✅ Caché
- Caché en memoria simple
- Preparado para TTL (no implementado aún en esta fase)

### ✅ DTOs
- Esquemas Pydantic para respuestas estructuradas
- Validación automática de datos

### ✅ Routers
- Endpoints RESTful con FastAPI
- Inyección de dependencias
- Manejo de errores HTTP

### ✅ Features y Predicción
- **Módulo de features**: Extracción de características numéricas de estadísticas
- **Modelo rule-based**: Predicción 1X2 basada en reglas transparentes
- **Features calculadas**:
  - Tasas de victoria, empate y derrota
  - Promedios de goles a favor/en contra
  - Diferencia de goles por partido
  - Forma reciente (últimos partidos)
  - Estadísticas head-to-head
- **Sistema de evaluación**: Métricas para evaluar el rendimiento del modelo
- **Logging**: Sistema de logging estructurado para debugging

## 🔮 Próximas Fases

- [x] Módulo de features para construir vectores de características
- [x] Modelo rule-based para predicción 1X2
- [x] Endpoint `/predictions/predict` para predicciones
- [x] Sistema de evaluación del modelo
- [x] Logging estructurado
- [ ] Implementar expiración real de caché (TTL)
- [ ] Añadir base de datos para persistencia
- [ ] Modelos de machine learning para complementar el rule-based
- [ ] Ajuste de pesos del predictor basado en evaluación
- [ ] Tests más completos con fixtures
- [ ] Rate limiting
- [ ] Dashboard de métricas de evaluación

## 📝 Notas

- El caché actualmente no expira automáticamente. El parámetro `ttl_seconds` está preparado para futuras implementaciones.
- Los tests usan mocks para no depender de la API externa.
- La estructura está diseñada para ser fácilmente extensible.

## 📄 Licencia

Este proyecto es de uso personal/educacional.

