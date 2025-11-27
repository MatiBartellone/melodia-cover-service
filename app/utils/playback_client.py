"""
Cliente HTTP para el servicio de Playback (via Traefik).
"""
import httpx
import logging
from pathlib import Path
from app.core.config import settings
from app.utils.auth_client import auth_client

logger = logging.getLogger(__name__)

class PlaybackClient:
    """Cliente para interactuar con el servicio de Playback"""
    
    def __init__(self):
        self.base_url = settings.traefik_url
        self.temp_path = Path(settings.temp_audio_path)
        self.temp_path.mkdir(parents=True, exist_ok=True)
    
    async def get_song_audio(self, song_id: str) -> str:
        """
        Descarga el audio de una canción desde el servicio de playback.
        
        Args:
            song_id: ID de la canción en catalog
            
        Returns:
            str: Ruta al archivo MP3 descargado
            
        Raises:
            Exception: Si falla la descarga
        """
        # Obtener token de autenticación
        token = await auth_client.get_token()
        
        # URL del endpoint de playback
        url = f"{self.base_url}/playback/songs/{song_id}/playback"
        
        # Ruta donde guardar el archivo
        output_path = self.temp_path / f"{song_id}_original.mp3"
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                headers = {"Authorization": f"Bearer {token}"}
                
                logger.info(f"Downloading audio for song {song_id} from playback service")
                
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                
                # El response puede ser un JSON con la URL de playback
                # o directamente el audio (dependiendo de la implementación)
                content_type = response.headers.get("content-type", "")
                
                if "application/json" in content_type:
                    # Si es JSON, obtener la URL y descargar
                    data = response.json()
                    playback_url = data.get("playback")
                    
                    if not playback_url:
                        raise ValueError("No playback URL in response")
                    
                    # Descargar desde la URL de playback
                    logger.info(f"Downloading from presigned URL: {playback_url}")
                    audio_response = await client.get(playback_url)
                    audio_response.raise_for_status()
                    audio_data = audio_response.content
                else:
                    # Si es directamente el audio
                    audio_data = response.content
                
                # Guardar el archivo
                with open(output_path, "wb") as f:
                    f.write(audio_data)
                
                logger.info(f"Successfully downloaded audio to {output_path}")
                return str(output_path)
                
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error downloading audio: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Failed to download audio: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error downloading audio: {str(e)}")
            raise Exception(f"Failed to download audio: {str(e)}")


# Instancia global del cliente
playback_client = PlaybackClient()
