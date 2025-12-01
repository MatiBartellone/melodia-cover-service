"""
Cliente HTTP para el servicio de Catalog (via Traefik).
"""
import httpx
import logging
import json
from typing import Dict, Any
from pathlib import Path
from app.core.config import settings
from app.utils.auth_client import auth_client

logger = logging.getLogger(__name__)

class CatalogClient:
    """Cliente para interactuar con el servicio de Catalog"""
    
    def __init__(self):
        self.base_url = settings.ROUTER_URL
        self.artist_id = settings.CATALOG_ARTIST_ID
        self.temp_path = Path(settings.TEMP_AUDIO_PATH)
        self.temp_path.mkdir(parents=True, exist_ok=True)
    
    async def get_song_metadata(self, song_id: str) -> Dict[str, Any]:
        """
        Obtiene los metadatos de una canción desde catalog.
        
        Args:
            song_id: ID de la canción en catalog
            
        Returns:
            Dict con los metadatos de la canción
            
        Raises:
            Exception: Si falla la consulta
        """
        token = await auth_client.get_token()
        url = f"{self.base_url}/catalog/songs/{song_id}"
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"Authorization": f"Bearer {token}"}
                
                logger.info(f"Fetching metadata for song {song_id} from catalog")
                
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Successfully fetched metadata for song {song_id}")
                return data
                
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching song metadata: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Failed to fetch song metadata: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error fetching song metadata: {str(e)}")
            raise Exception(f"Failed to fetch song metadata: {str(e)}")

    async def get_song_audio(self, song_id: str) -> str:
        """
        Descarga el audio de una canción desde el servicio de catalog.
        
        Args:
            song_id: ID de la canción en catalog
            
        Returns:
            str: Ruta al archivo MP3 descargado
            
        Raises:
            Exception: Si falla la descarga
        """
        # Obtener token de autenticación
        token = await auth_client.get_token()
        
        # URL del endpoint de playback (en catalog service)
        url = f"{self.base_url}/catalog/songs/{song_id}/playback"
        
        # Ruta donde guardar el archivo
        output_path = self.temp_path / f"{song_id}_original.mp3"
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                headers = {"Authorization": f"Bearer {token}"}
                
                logger.info(f"Downloading audio for song {song_id} from catalog service")
                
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
    
    async def create_song(
        self,
        title: str,
        artists_ids: list[str],
        artists_names: list[str],
        audio_file_path: str,
        collection_id: str = None,
        regions: list[str] = None
    ) -> str:
        """
        Publica una nueva canción en catalog.
        
        Args:
            title: Título de la canción
            artists_ids: Lista de IDs de artistas
            artists_names: Lista de nombres de artistas
            audio_file_path: Ruta al archivo MP3
            collection_id: ID de la colección/álbum (opcional)
            regions: Lista de regiones donde estará disponible (opcional)
            
        Returns:
            str: ID de la canción creada
            
        Raises:
            Exception: Si falla la creación
        """
        token = await auth_client.get_token()
        url = f"{self.base_url}/catalog/songs"
        
        # Preparar metadata
        metadata = {
            "title": title,
            "artists_ids": artists_ids,
            "artists_names": artists_names,
            "has_video": False,
            "anticipated": False,
            "regions": regions or ["AR", "CL", "UY", "PE", "CO", "MX", "ES"]  # Regiones por defecto
        }
        
        if collection_id:
            metadata["collection_id"] = collection_id
        
        try:
            async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
                headers = {"Authorization": f"Bearer {token}"}
                
                logger.info(f"Creating song in catalog: {title}")
                logger.info(f"📍 Target URL: {url}")
                
                # Preparar multipart/form-data
                with open(audio_file_path, "rb") as audio_file:
                    file_size = Path(audio_file_path).stat().st_size
                    logger.info(f"📦 Preparing multipart upload - File size: {file_size / (1024*1024):.2f} MB")
                    
                    files = {
                        "file": ("cover.mp3", audio_file, "audio/mpeg")
                    }
                    data = {
                        "metadata": json.dumps(metadata)
                    }
                    
                    logger.info(f"🚀 Starting HTTP POST request...")
                    response = await client.post(
                        url,
                        headers=headers,
                        files=files,
                        data=data
                    )
                    logger.info(f"📥 Response received: {response.status_code}")
                    response.raise_for_status()
                
                result = response.json()
                song_id = result.get("id")
                
                if not song_id:
                    raise ValueError("No song ID in response")
                
                logger.info(f"Successfully created song in catalog with ID: {song_id}")
                return song_id
                
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error creating song: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Failed to create song in catalog: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error creating song: {str(e)}")
            raise Exception(f"Failed to create song in catalog: {str(e)}")


# Instancia global del cliente
catalog_client = CatalogClient()
