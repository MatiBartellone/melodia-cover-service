# USAR IMAGEN BASE DE NVIDIA (Incluye Python y CUDA)
FROM nvidia/cuda:12.2.0-runtime-ubuntu22.04 AS base

# Evitar prompts interactivos durante la instalación
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Forzar codificación UTF-8 para evitar errores de ASCII
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV PYTHONIOENCODING=utf-8

WORKDIR /app

# Instalar Python y dependencias del sistema (ffmpeg, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 \
    python3-dev \
    python3-pip \
    build-essential \
    libpq-dev \
    ffmpeg \
    libsndfile1 \
    pkg-config \
    libavcodec-dev \
    libavformat-dev \
    libavutil-dev \
    libswscale-dev \
    libswresample-dev \
    libavdevice-dev \
    libavfilter-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar
COPY requirements.txt .
# Actualizar herramientas de compilación críticas (Pip < 24.1 requerido para omegaconf 2.0.6)
RUN pip3 install --no-cache-dir pip==24.0 setuptools wheel

# Instalar dependencias de compilación críticas primero
RUN pip3 install --no-cache-dir numpy==1.24.3
RUN pip3 install --no-cache-dir pyworld
RUN pip3 install --no-cache-dir "Cython<3"
RUN pip3 install --no-cache-dir --no-build-isolation av==10.0.0

# Instalar PyTorch con soporte CUDA explícito (Evita problemas de versión y CPU-only)
RUN pip3 install --no-cache-dir torch==2.3.1 torchaudio==2.3.1 --index-url https://download.pytorch.org/whl/cu121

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
EXPOSE 8080
ENTRYPOINT ["./entrypoint.sh"]
