#!/bin/bash

# Script para verificar si la API está activa
# Uso: ./verificar_api.sh

echo "🔍 Verificando estado de la API..."
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar que el servidor esté corriendo
echo "1. Verificando servidor local..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}   ✅ Servidor activo${NC}"
else
    echo -e "${RED}   ❌ Servidor no está corriendo${NC}"
    echo "   Ejecuta: uvicorn app.main:app --reload"
    exit 1
fi

echo ""
echo "2. Probando conexión con API-Football..."
echo "   (Probando con Premier League, fecha 2024-12-15)"

RESPONSE=$(curl -s "http://localhost:8000/matches/upcoming?league_id=39&date=2024-12-15")

if echo "$RESPONSE" | grep -q "You are not subscribed"; then
    echo -e "${YELLOW}   ⏳ API aún no está activa (pending approval)${NC}"
    echo "   Espera unos minutos y vuelve a intentar"
elif echo "$RESPONSE" | grep -q "Error al obtener"; then
    echo -e "${RED}   ❌ Error en la API${NC}"
    echo "   Respuesta: $RESPONSE"
elif echo "$RESPONSE" | grep -q "response"; then
    echo -e "${GREEN}   ✅ ¡API ACTIVA! La suscripción fue aprobada${NC}"
    echo "   Puedes usar todos los endpoints ahora"
else
    echo -e "${YELLOW}   ⚠️  Respuesta inesperada${NC}"
    echo "$RESPONSE" | head -5
fi

echo ""
echo "📖 Para probar manualmente:"
echo "   curl http://localhost:8000/matches/upcoming?league_id=39&date=2024-12-15"
echo "   O visita: http://localhost:8000/docs"


