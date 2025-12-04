#!/bin/bash
set -e

echo "=================================================="
echo "🎵 Melodia Cover Service - Starting..."
echo "=================================================="

# Ejecutar script de inicialización de modelos
# TEMPORALMENTE DESHABILITADO para permitir deploy rápido en Cloud Run
# Los modelos se descargarán bajo demanda en el primer uso
# echo ""
# echo "📦 Initializing voice models..."
# python3 init_models.py
# if [ $? -ne 0 ]; then
#     echo "⚠️  Warning: Model initialization had issues"
#     echo "   The service will start anyway, but some features may not work"
# fi

echo ""
echo "🚀 Starting FastAPI server..."
echo "=================================================="
echo ""

# Iniciar el servidor con soporte para Proxy y monitoreo con New Relic
exec newrelic-admin run-program uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8090} --proxy-headers --forwarded-allow-ips '*'