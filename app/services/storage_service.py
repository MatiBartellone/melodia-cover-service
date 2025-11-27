"""
Servicio para almacenamiento de archivos en Cloudflare R2.
"""
import boto3
import logging
from pathlib import Path
from uuid import UUID
from app.core.config import settings

logger = logging.getLogger(__name__)

class StorageService:
    """Servicio para subir y gestionar archivos en Cloudflare R2"""
    
    def __init__(self):
        # Configurar cliente S3 para R2
        self.s3_client = boto3.client(
            's3',
            endpoint_url=settings.r2_endpoint,
            aws_access_key_id=settings.r2_access_key_id,
            aws_secret_access_key=settings.r2_secret_access_key,
            region_name='auto'
        )
        self.bucket = settings.r2_bucket
        self.public_url = settings.r2_public_url
    
    def upload_audio(self, file_path: str, cover_id: UUID) -> tuple[str, str, int]:
        """
        Sube un archivo de audio a R2.
        
        Args:
            file_path: Ruta al archivo MP3 local
            cover_id: UUID del cover
            
        Returns:
            Tupla con (asset_key, asset_url, asset_size)
            
        Raises:
            Exception: Si falla la subida
        """
        # Generar key para R2
        asset_key = f"covers/{cover_id}.mp3"
        
        try:
            # Obtener tamaño del archivo
            file_size = Path(file_path).stat().st_size
            
            logger.info(f"Uploading audio to R2: {asset_key}")
            
            # Subir archivo
            with open(file_path, 'rb') as f:
                self.s3_client.upload_fileobj(
                    f,
                    self.bucket,
                    asset_key,
                    ExtraArgs={
                        'ContentType': 'audio/mpeg',
                        'ACL': 'public-read'  # Hacer público
                    }
                )
            
            # Generar URL pública
            asset_url = f"{self.public_url}/{asset_key}"
            
            logger.info(f"Successfully uploaded audio to R2: {asset_url}")
            
            return asset_key, asset_url, file_size
            
        except Exception as e:
            logger.error(f"Error uploading to R2: {str(e)}")
            raise Exception(f"Failed to upload audio to R2: {str(e)}")
    
    def get_audio_url(self, asset_key: str) -> str:
        """
        Genera la URL pública de un archivo en R2.
        
        Args:
            asset_key: Clave del archivo en R2
            
        Returns:
            URL pública del archivo
        """
        return f"{self.public_url}/{asset_key}"
    
    def delete_audio(self, asset_key: str):
        """
        Elimina un archivo de R2.
        
        Args:
            asset_key: Clave del archivo en R2
        """
        try:
            logger.info(f"Deleting audio from R2: {asset_key}")
            self.s3_client.delete_object(Bucket=self.bucket, Key=asset_key)
            logger.info(f"Successfully deleted audio from R2: {asset_key}")
        except Exception as e:
            logger.error(f"Error deleting from R2: {str(e)}")
            # No lanzar excepción, solo loggear


# Instancia global del servicio
storage_service = StorageService()
