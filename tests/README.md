# Tests del Cover Service

## Estrategia de Testing

Esta suite de tests está diseñada para ser **ligera y rápida**, ideal para CI/CD.

### Lo que SÍ testea:
- **Endpoints HTTP**: Verifica que la API responde correctamente
- **Lógica de negocio**: Validación de covers existentes vs nuevos
- **Schemas y validación**: Modelos de datos y respuestas
- **Mocks**: Simula repositorios y servicios externos

### Lo que NO testea:
- **Procesamiento de audio real**: Demucs, separación de stems
- **Conversión de voz con RVC**: Inferencia de modelos ML
- **Subida a R2**: Storage real
- **Publicación en Catalog**: Llamadas HTTP reales

## Ejecutar los tests

```bash
# Todos los tests
pytest

# Con cobertura
pytest --cov=app --cov-report=html

# Solo tests rápidos (sin ML)
pytest -m "not slow"

# Verbose
pytest -v
```

## Estructura

```
tests/
├── conftest.py           # Configuración y fixtures
├── test_cover_service.py # Tests de lógica de negocio
└── test_endpoints.py     # Tests de endpoints HTTP
```

## CI/CD

Estos tests corren automáticamente en GitHub Actions en cada push/PR.
Son deliberadamente simples para evitar:
- Timeout por procesamiento largo
- Falta de espacio por modelos pesados
- Necesidad de GPU

Para tests end-to-end con procesamiento real, ejecutar manualmente en entorno con GPU.
