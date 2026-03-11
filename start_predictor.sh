#!/bin/bash

# Script para iniciar el servidor y el predictor

echo "🚀 Iniciando servidor FastAPI..."
cd "$(dirname "$0")"

# Matar cualquier servidor existente
pkill -f "uvicorn app.main:app" 2>/dev/null
sleep 2

# Iniciar servidor en background
python3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 > /tmp/uvicorn.log 2>&1 &

# Esperar a que el servidor esté listo
echo "⏳ Esperando a que el servidor inicie..."
for i in {1..15}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Servidor listo!"
        sleep 1  # Dar un segundo extra para asegurar
        break
    fi
    if [ $i -eq 15 ]; then
        echo "⚠️  El servidor está tardando más de lo esperado..."
        echo "   Revisando logs..."
        tail -10 /tmp/uvicorn.log 2>/dev/null || echo "   No hay logs disponibles"
        echo ""
        echo "   Intentando continuar de todas formas..."
    fi
    sleep 1
done

# Ejecutar el CLI
echo ""
echo "🎯 Iniciando predictor interactivo..."
echo ""
python3 predictor_cli.py

# Cuando termine el CLI, dejar el servidor corriendo
echo ""
echo "💡 El servidor sigue corriendo en segundo plano."
echo "   Para detenerlo: pkill -f 'uvicorn app.main:app'"

