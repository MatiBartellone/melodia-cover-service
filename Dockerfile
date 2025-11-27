FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
  POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

# instalar dependencias del sistema necesarias para psycopg
RUN apt-get update \
  && apt-get install -y --no-install-recommends build-essential libpq-dev gcc \
  && rm -rf /var/lib/apt/lists/*

# copiar requirements e instalar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE ${PORT:-8090}

# Stage dev
FROM base AS dev
CMD ["sh", "-c", "newrelic-admin run-program uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8090}"]
