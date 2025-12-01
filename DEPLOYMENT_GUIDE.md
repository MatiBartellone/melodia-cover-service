# Guía de Despliegue en la Nube (Arquitectura Híbrida CPU/GPU)

Esta guía describe cómo desplegar `melodia-cover-service` utilizando una arquitectura desacoplada donde la API corre en instancias CPU económicas y el procesamiento pesado corre en instancias GPU.

## Arquitectura

- **API Service (CPU)**: Maneja las peticiones HTTP, validaciones y encola tareas.
- **Worker Service (GPU)**: Consume tareas de la cola y ejecuta la separación de audio y modelos de voz.
- **Redis**: Broker de mensajería para comunicar API y Worker.
- **Base de Datos (PostgreSQL)**: Almacenamiento persistente.
- **Object Storage (R2/S3)**: Almacenamiento de archivos de audio.

## Requisitos Previos

- Docker y Docker Compose (para local).
- Cuenta en proveedor Cloud (AWS, GCP, Azure, etc.).
- Instancia de Redis (puede ser gestionada o en contenedor).

## Configuración de Docker

Utilizamos la **misma imagen Docker** para ambos servicios, pero variamos el comando de inicio.

### 1. Construir la Imagen

```bash
docker build -t melodia-cover-service:latest .
```

### 2. Desplegar API (CPU)

Esta instancia **NO** requiere GPU. Puede ser un contenedor estándar (ej. AWS Fargate, Cloud Run, K8s Pod).

**Variables de Entorno:**
- `REDIS_URL`: `redis://<redis-host>:6379/0`
- `DATABASE_URL`: `postgresql://...`
- `AWS_ACCESS_KEY_ID`: ...
- `AWS_SECRET_ACCESS_KEY`: ...

**Comando de Inicio:**
```bash
# El comando por defecto del Dockerfile ya es correcto para la API
uvicorn app.main:app --host 0.0.0.0 --port 8090
```

### 3. Desplegar Worker (GPU)

Esta instancia **REQUIERE** GPU (NVIDIA).

**Variables de Entorno:**
- Las mismas que la API.

**Comando de Inicio:**
```bash
celery -A app.core.celery_app.celery_app worker --loglevel=info
```

**Configuración de GPU (Docker):**
Asegúrate de pasar el flag `--gpus all` o configurar el runtime de nvidia.

```bash
docker run --gpus all melodia-cover-service:latest celery -A app.core.celery_app.celery_app worker --loglevel=info
```

## Verificación

1.  Envía una petición POST a `/api/v1/covers`.
2.  La API responderá inmediatamente con estado `pending`.
3.  Revisa los logs del **Worker**. Deberías ver:
    ```text
    [INFO/MainProcess] Task process_cover_task[...] received
    [INFO/ForkPoolWorker-1] Starting background processing for song ...
    ```
4.  Cuando termine, el Worker actualizará el estado en la base de datos.
