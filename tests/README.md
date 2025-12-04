# Tests del Cover Service

## Estado Actual

⚠️ **Los tests están deshabilitados en CI/CD** debido a la complejidad de las dependencias (PyTorch, RVC, Demucs, Fairseq).

Este servicio se testea **manualmente** en entornos con GPU donde todas las dependencias están disponibles.

## ¿Por qué no hay tests en CI?

1. **Dependencias pesadas**: PyTorch, Demucs, Fairseq requieren compilación y ~2GB de espacio
2. **Incompatibilidades**: hydra-core tiene bugs con Python 3.11 y dataclasses
3. **Conflictos de versiones**: numpy, omegaconf tienen restricciones conflictivas
4. **GPU requerida**: El procesamiento real requiere GPU, no disponible en GitHub Actions

## Testing Manual

Para testear localmente (requiere GPU y todas las dependencias instaladas):

```bash
# En entorno Docker con GPU
docker compose up --build

# Probar endpoint de voces
curl http://localhost:8090/api/v1/voices

# Crear un cover
curl -X POST http://localhost:8090/api/v1/covers \
  -H "Content-Type: application/json" \
  -d '{"song_id": "68fac2e4dce72beb5952a9f8", "voice_model": "freddy_mercury"}'
```

## CI/CD

El workflow de CI solo verifica que las dependencias básicas se instalen correctamente.
No ejecuta tests para evitar los problemas mencionados arriba.
