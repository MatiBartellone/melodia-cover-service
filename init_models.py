#!/usr/bin/env python3
"""
Script de inicialización para descargar modelos de voz desde Cloudflare R2.
Se ejecuta al iniciar el contenedor si los modelos no están presentes.
"""

import os
import sys
from pathlib import Path
import boto3
from botocore.config import Config
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Configuración de R2
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID")
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")
R2_BUCKET = os.getenv("R2_BUCKET", "melodia-tracks")
R2_ENDPOINT = os.getenv("R2_ENDPOINT")

# Directorio local de modelos
MODELS_DIR = Path("/app/models")

# Lista de modelos a descargar
MODELS = [
    "freddie_mercury",
    "michael_jackson",
    "gustavo_cerati",
    "homero_simpson"
]

# Archivos por modelo
MODEL_FILES = ["model.pth", "model.index", "metadata.json"]


def check_r2_config():
    """Verifica que la configuración de R2 esté presente."""
    if not all([R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_ENDPOINT]):
        logger.warning("⚠️  R2 configuration not found. Models will not be downloaded.")
        logger.warning("    Set R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_ENDPOINT")
        return False
    return True


def get_s3_client():
    """Crea y retorna un cliente S3 configurado para R2."""
    return boto3.client(
        "s3",
        endpoint_url=R2_ENDPOINT,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        config=Config(signature_version="s3v4"),
        region_name="auto"
    )


def model_exists_locally(model_name: str) -> bool:
    """Verifica si un modelo ya existe localmente con todos sus archivos."""
    model_dir = MODELS_DIR / model_name
    if not model_dir.exists():
        return False
    
    # Verificar que todos los archivos necesarios existan
    for file_name in MODEL_FILES:
        if not (model_dir / file_name).exists():
            return False
    
    return True


def download_model(s3_client, model_name: str):
    """Descarga un modelo completo desde R2."""
    logger.info(f"📥 Downloading model: {model_name}")
    
    # Crear directorio del modelo
    model_dir = MODELS_DIR / model_name
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Descargar cada archivo
    for file_name in MODEL_FILES:
        s3_key = f"models/{model_name}/{file_name}"
        local_path = model_dir / file_name
        
        try:
            logger.info(f"   Downloading {file_name}...")
            s3_client.download_file(R2_BUCKET, s3_key, str(local_path))
            
            # Verificar tamaño
            size_mb = local_path.stat().st_size / (1024 * 1024)
            logger.info(f"   ✓ {file_name} downloaded ({size_mb:.2f} MB)")
            logger.info(f"   📍 Saved to: {local_path.absolute()}")
            
        except Exception as e:
            logger.error(f"   ✗ Failed to download {file_name}: {e}")
            raise


def download_all_models():
    """Descarga todos los modelos necesarios desde R2."""
    logger.info("=" * 60)
    logger.info("🚀 Voice Models Initialization")
    logger.info("=" * 60)
    
    # Verificar configuración de R2
    if not check_r2_config():
        logger.error("❌ Cannot download models without R2 configuration")
        logger.info("💡 Tip: Mount models as a volume or provide R2 credentials")
        return False
    
    # Crear directorio de modelos
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Crear cliente S3
    try:
        s3_client = get_s3_client()
    except Exception as e:
        logger.error(f"❌ Failed to create R2 client: {e}")
        return False
    
    # Verificar y descargar modelos
    models_to_download = []
    for model_name in MODELS:
        if model_exists_locally(model_name):
            logger.info(f"✓ Model already exists: {model_name}")
        else:
            models_to_download.append(model_name)
    
    if not models_to_download:
        logger.info("✅ All models are already present locally")
        return True
    
    logger.info(f"\n📦 Models to download: {len(models_to_download)}")
    for model_name in models_to_download:
        logger.info(f"   - {model_name}")
    
    # Descargar modelos faltantes
    total_downloaded = 0
    for model_name in models_to_download:
        try:
            download_model(s3_client, model_name)
            total_downloaded += 1
            logger.info(f"✅ Model downloaded: {model_name}\n")
        except Exception as e:
            logger.error(f"❌ Failed to download {model_name}: {e}")
            logger.error("   Continuing with other models...\n")
    
    logger.info("=" * 60)
    logger.info(f"✅ Download complete: {total_downloaded}/{len(models_to_download)} models")
    logger.info("=" * 60)
    
    return total_downloaded > 0


def main():
    """Función principal."""
    try:
        success = download_all_models()
        if not success:
            logger.warning("⚠️  Some models may be missing")
            logger.warning("    The service will start but voice conversion may fail")
        else:
            logger.info("🎉 All models ready!")
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("\n⚠️  Download interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
