#!/bin/bash

# Script para ejecutar tests con cobertura

echo "Ejecutando tests con cobertura..."
pytest --cov=app --cov-report=html --cov-report=json --cov-report=term -v

echo ""
echo "Reporte de cobertura generado en htmlcov/index.html"
