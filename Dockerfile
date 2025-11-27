FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
  POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

# Instalar dependencias del sistema: PostgreSQL, ffmpeg (para procesamiento de audio)
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
     build-essential \
     libpq-dev \
     gcc \
     ffmpeg \
     libsndfile1 \
  && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Crear directorios necesarios
RUN mkdir -p /app/models /tmp/covers

# Copiar código de la aplicación
COPY . .

# Modelos de voz (descomentar cuando estén disponibles)
# COPY models/peppa_pig.pth /app/models/
# COPY models/freddy_mercury.pth /app/models/
# COPY models/homero_simpson.pth /app/models/
# COPY models/hubert_base.pt /app/models/

EXPOSE ${PORT:-8090}

# Stage dev
FROM base AS dev
CMD ["sh", "-c", "newrelic-admin run-program uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8090}"]
