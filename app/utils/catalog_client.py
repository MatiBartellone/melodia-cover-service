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
        self.base_url = settings.traefik_url
        self.artist_id = settings.catalog_artist_id
    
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
    
    async def create_song(
        self,
        title: str,
        artists_ids: list[str],
        artists_names: list[str],
        audio_file_path: str,
        duration_ms: int,
        cover_url: str = None,
        collection_id: str = None
    ) -> str:
        """
        Publica una nueva canción en catalog.
        
        Args:
            title: Título de la canción
            artists_ids: Lista de IDs de artistas
            artists_names: Lista de nombres de artistas
            audio_file_path: Ruta al archivo MP3
            duration_ms: Duración en milisegundos
            cover_url: URL de la portada (opcional)
            collection_id: ID de la colección/álbum (opcional)
            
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
            "regions": ["AR", "CL", "UY", "PE", "CO", "MX", "ES"]  # Regiones por defecto
        }
        
        if cover_url:
            metadata["cover_url"] = cover_url
        
        if collection_id:
            metadata["collection_id"] = collection_id
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                headers = {"Authorization": f"Bearer {token}"}
                
                logger.info(f"Creating song in catalog: {title}")
                
                # Preparar multipart/form-data
                with open(audio_file_path, "rb") as audio_file:
                    files = {
                        "file": ("cover.mp3", audio_file, "audio/mpeg")
                    }
                    data = {
                        "metadata": json.dumps(metadata)
                    }
                    
                    response = await client.post(
                        url,
                        headers=headers,
                        files=files,
                        data=data
                    )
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
