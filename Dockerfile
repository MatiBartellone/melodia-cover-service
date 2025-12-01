# USAR IMAGEN BASE DE NVIDIA (Incluye Python y CUDA)
FROM nvidia/cuda:12.2.0-runtime-ubuntu22.04 AS base

# Evitar prompts interactivos durante la instalación
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instalar Python y dependencias del sistema (ffmpeg, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 \
    python3-pip \
    build-essential \
    libpq-dev \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar
COPY requirements.txt .
# Nota: Asegúrate de que tus librerías (torch, etc.) sean versiones compatibles con CUDA
RUN pip3 install --no-cache-dir -r requirements.txt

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
