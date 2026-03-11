"""
Aplicación principal FastAPI para Futbol Predictor.
"""
from fastapi import FastAPI
from app.config import settings
from app.routers import healthcheck, matches, teams, predictions

# Crear instancia de FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API para análisis y predicción de partidos de fútbol"
)

# Incluir routers
app.include_router(healthcheck.router)
app.include_router(matches.router)
app.include_router(teams.router)
app.include_router(predictions.router)


@app.get("/")
async def root() -> dict:
    """
    Endpoint raíz de la API.
    
    Returns:
        Mensaje de bienvenida
    """
    return {"message": "Futbol predictor backend running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

