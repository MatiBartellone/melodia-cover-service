# USAR IMAGEN BASE DE NVIDIA (Incluye Python y CUDA)
FROM nvidia/cuda:12.2.0-runtime-ubuntu22.04 AS base

# Evitar prompts interactivos durante la instalación
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instalar Python y dependencias del sistema (ffmpeg, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 \
    python3.11-dev \
    python3-pip \
    build-essential \
    libpq-dev \
    ffmpeg \
    libsndfile1 \
    libatlas-base-dev \
    gfortran \
    gcc \
    g++ \
    cython3 \
    && rm -rf /var/lib/apt/lists/*

# Actualizar pip, setuptools y wheel
RUN pip3 install --no-cache-dir --upgrade pip setuptools wheel

# Copiar requirements e instalar las dependencias principales primero
COPY requirements.txt .

# Instalar dependencias base que no causan problemas
RUN pip3 install --no-cache-dir \
    "numpy<2.0.0" \
    "Cython<3.0.0" \
    fastapi sqlmodel uvicorn pydantic pydantic-settings \
    psycopg sqlalchemy psycopg2-binary python-jose newrelic \
    boto3 python-dotenv tqdm pytest pytest-cov httpx

# Instalar dependencias de audio
RUN pip3 install --no-cache-dir \
    "demucs>=4.0.0" \
    "librosa>=0.10.0" \
    "soundfile>=0.12.0" \
    "pydub>=0.25.0" \
    "torch>=2.0.0" \
    "torchaudio>=2.0.0" \
    torchcodec \
    av \
    faiss-cpu \
    praat-parselmouth

# Intentar instalar rvc-python, ignorando errores de dependencias opcionales
RUN pip3 install --no-cache-dir rvc-python || \
    pip3 install --no-cache-dir --no-deps rvc-python

# Crear directorios
RUN mkdir -p /app/models /tmp/covers

# Copiar scripts de inicialización primero
COPY init_models.py .
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

# Copiar el resto del código
COPY . .

# EXPOSE y CMD
EXPOSE ${PORT:-8090}
ENTRYPOINT ["./entrypoint.sh"]
