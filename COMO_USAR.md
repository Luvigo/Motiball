# 🎯 Cómo Usar el Predictor de Partidos

Guía rápida para analizar partidos con el sistema de predicción.

## 🌐 Método 1: Desde el Navegador (Recomendado)

### Paso 1: Abre la Documentación
Ve a: **http://localhost:8000/docs**

### Paso 2: Busca el Endpoint
Busca y haz clic en: **POST /predictions/predict**

### Paso 3: Haz Clic en "Try it out"

### Paso 4: Completa los Datos del Partido

Necesitas proporcionar:
- **home_team_id**: ID del equipo local
- **away_team_id**: ID del equipo visitante  
- **league_id**: ID de la liga
- **season**: Año de la temporada (ej: 2024)
- **match_date**: Fecha del partido en formato ISO

### Ejemplo de Request:

```json
{
  "home_team_id": 65,
  "away_team_id": 66,
  "league_id": 39,
  "season": 2024,
  "match_date": "2024-12-15T16:30:00Z"
}
```

### Paso 5: Haz Clic en "Execute"

### Paso 6: Verás los Resultados

- **En el navegador**: Respuesta JSON con probabilidades
- **En la terminal del servidor**: Análisis completo formateado

## 💻 Método 2: Desde la Terminal (curl)

### Comando Básico:

```bash
curl -X POST "http://localhost:8000/predictions/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "home_team_id": 65,
    "away_team_id": 66,
    "league_id": 39,
    "season": 2024,
    "match_date": "2024-12-15T16:30:00Z"
  }'
```

### Ver Resultado Formateado:

```bash
curl -X POST "http://localhost:8000/predictions/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "home_team_id": 65,
    "away_team_id": 66,
    "league_id": 39,
    "season": 2024,
    "match_date": "2024-12-15T16:30:00Z"
  }' | python3 -m json.tool
```

## 📋 Cómo Encontrar IDs de Equipos

### Opción 1: Desde la API

Puedes usar el endpoint `/matches/upcoming` para ver partidos y sus IDs:

```bash
curl "http://localhost:8000/matches/upcoming?league_id=39&date=2024-12-15"
```

### Opción 2: IDs Comunes de Premier League

- **65**: Manchester City FC
- **66**: Manchester United FC
- **61**: Chelsea FC
- **354**: Crystal Palace FC
- **397**: Brighton & Hove Albion FC
- **73**: Tottenham Hotspur FC
- **340**: Southampton FC

## 🏆 IDs de Ligas Principales

- **39**: Premier League (PL)
- **140**: La Liga (PD)
- **78**: Bundesliga (BL1)
- **135**: Serie A (SA)
- **61**: Ligue 1 (FL1)

## 📊 Qué Verás en la Terminal

Cuando hagas una predicción, verás en la terminal del servidor:

```
======================================================================
                    ⚽ PREDICCIÓN DE PARTIDO ⚽
======================================================================

📅 Partido:
   Equipo Local:   65
   Equipo Visitante: 66
   Liga:           39
   Temporada:      2024
   Fecha:          2024-12-15T16:30:00Z

🎯 RESULTADO PREDICHO:
   ⭐ VICTORIA LOCAL

📊 PROBABILIDADES:
   Victoria Local:    45.2% ████████████████████
   Empate:            25.3% ████████████
   Victoria Visitante: 29.5% ██████████████

💡 EXPLICACIÓN:
   El equipo local tiene mejor tasa de victorias, mejor promedio
   de goles a favor y la ventaja de jugar en casa...

🔍 FEATURES UTILIZADAS:
   Win Rate Local:     0.67
   Win Rate Visitante: 0.50
   ...
```

## ⚠️ Notas Importantes

1. **Para estadísticas de equipos**: El endpoint `/teams/{id}/stats` ahora requiere el parámetro `league_id`:
   ```
   GET /teams/65/stats?season=2024&league_id=39
   ```

2. **Football-Data.org**: Tiene limitaciones comparado con API-Football, pero funciona bien para predicciones básicas.

3. **Output en Terminal**: El análisis completo solo se muestra en la terminal donde corre el servidor, no en el navegador.

## 🚀 Ejemplo Completo

1. Abre: http://localhost:8000/docs
2. Ve a: POST /predictions/predict
3. Usa este ejemplo:
   ```json
   {
     "home_team_id": 65,
     "away_team_id": 66,
     "league_id": 39,
     "season": 2024,
     "match_date": "2024-12-15T16:30:00Z"
   }
   ```
4. Ejecuta y mira la terminal del servidor para ver el análisis completo

