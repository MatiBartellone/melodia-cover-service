import os
import logging
import boto3
from pathlib import Path
from dotenv import load_dotenv
from botocore.exceptions import ClientError

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

# Configuración
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID")
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")
R2_BUCKET = os.getenv("R2_BUCKET")
R2_ENDPOINT = os.getenv("R2_ENDPOINT")

# Directorio donde se guardarán los modelos
# CAMBIO: Usamos 'app/voices_rvc' para evitar conflictos con 'app/models' (código fuente)
MODELS_DIR = Path("app/voices_rvc")

# Lista de modelos a descargar
MODELS_TO_DOWNLOAD = [
    "freddie_mercury",
    "michael_jackson",
    "gustavo_cerati",
    "homero_simpson"
]

# Archivos requeridos por modelo
MODEL_FILES = [
    "model.pth",
    "model.index",
    "metadata.json"
]

def get_s3_client():
    if not all([R2_ENDPOINT, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY]):
        raise ValueError("Missing R2 configuration in environment variables")
        
    return boto3.client(
        's3',
        endpoint_url=R2_ENDPOINT,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        region_name='auto'
    )

def download_model(s3_client, model_name, force_redownload=False):
    logger.info(f"Checking model: {model_name}")
    model_dir = MODELS_DIR / model_name
    model_dir.mkdir(parents=True, exist_ok=True)
    
    for file_name in MODEL_FILES:
        local_path = model_dir / file_name
        # En R2 están bajo 'models/', pero localmente los guardamos en 'voices_rvc/'
        s3_key = f"models/{model_name}/{file_name}"
        
        if local_path.exists() and not force_redownload:
            logger.info(f"   ✓ File exists: {file_name}")
            continue
        
        if local_path.exists() and force_redownload:
            logger.info(f"   🔄 Force redownload: {file_name}")
            local_path.unlink()  # Delete old version
            
        logger.info(f"   ⬇ Downloading {file_name}...")
        
        try:
            s3_client.download_file(R2_BUCKET, s3_key, str(local_path))
            
            # Verificar tamaño
            if local_path.exists():
                size_mb = local_path.stat().st_size / (1024 * 1024)
                logger.info(f"   ✓ {file_name} downloaded ({size_mb:.2f} MB)")
                logger.info(f"   📍 Saved to: {local_path.absolute()}")
            else:
                logger.error(f"   ✗ File not found after download: {file_name}")
            
        except ClientError as e:
            if e.response['Error']['Code'] == "404":
                logger.error(f"   ✗ File not found in R2: {s3_key}")
            else:
                logger.error(f"   ✗ Error downloading {file_name}: {e}")
        except Exception as e:
            logger.error(f"   ✗ Unexpected error: {e}")

def main():
    logger.info("============================================================")
    logger.info("🚀 Voice Models Initialization")
    logger.info(f"📂 Target Directory: {MODELS_DIR.absolute()}")
    logger.info("============================================================")
    
    # Check if force redownload is enabled
    force_redownload = os.getenv("FORCE_REDOWNLOAD_MODELS", "false").lower() == "true"
    if force_redownload:
        logger.warning("⚠️  FORCE_REDOWNLOAD_MODELS=true - Will redownload all models")
    
    try:
        s3_client = get_s3_client()
        
        for model in MODELS_TO_DOWNLOAD:
            download_model(s3_client, model, force_redownload=force_redownload)
            
        logger.info("🎉 All models ready!")
        
    except Exception as e:
        logger.error(f"Failed to initialize models: {e}")
        exit(1)

if __name__ == "__main__":
    main()
