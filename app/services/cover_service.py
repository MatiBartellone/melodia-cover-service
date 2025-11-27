import logging
from uuid import UUID
from typing import Optional
from app.models.cover_model import Cover
from app.repositories.cover_repository import cover_repository
from app.utils.catalog_client import catalog_client
from app.utils.playback_client import playback_client
from app.services.storage_service import storage_service
from app.schemas.cover_schemas import (
    CreateCoverRequest,
    CreateCoverResponse,
    CoverResponse
)
from app.core.voices import is_valid_voice, get_voice_model

logger = logging.getLogger(__name__)

class CoverService:
    
    async def create_cover(self, request: CreateCoverRequest) -> CreateCoverResponse:
        existing = cover_repository.find_by_song_and_voice(
            request.song_id,
            request.voice_model
        )
        
        if existing:
            logger.info(f"Cover already exists: {existing.id}")
            return CreateCoverResponse(
                cover_id=existing.id,
                generated_song_id=existing.generated_song_id,
                message="Cover ya existe",
                is_new=False
            )
        
        if not is_valid_voice(request.voice_model):
            raise ValueError(f"Modelo de voz '{request.voice_model}' no disponible")
        
        try:
            song_metadata = await catalog_client.get_song_metadata(request.song_id)
        except Exception as e:
            logger.error(f"Error fetching song metadata: {str(e)}")
            raise ValueError(f"No se pudo obtener información de la canción: {str(e)}")
        
        logger.info(f"Processing cover for song {request.song_id} with voice {request.voice_model}")
        
        original_audio_path = await playback_client.get_song_audio(
            song_metadata.get('_id') or song_metadata.get('id')
        )
        
        # TODO: Implementar procesamiento de audio con Demucs + RVC
        # Por ahora usar el audio original como placeholder
        final_audio_path = original_audio_path
        
        # Subir a R2
        logger.info(f"Uploading processed audio to R2")
        asset_key, asset_url, asset_size = storage_service.upload_audio(
            final_audio_path,
            UUID()  # Temporary UUID for storage
        )
        
        # Obtener info de la voz
        voice_info = get_voice_model(request.voice_model)
        
        # Publicar en catalog
        logger.info(f"Publishing cover to catalog")
        generated_song_id = await catalog_client.create_song(
            title=f"{song_metadata.get('title', 'Unknown')} ({voice_info['name']} Cover)",
            artists_ids=song_metadata.get('artists_ids', []),
            artists_names=song_metadata.get('artists_names', ['Unknown']),
            audio_file_path=final_audio_path,
            duration_ms=song_metadata.get('duration_ms', 0),
            cover_url=song_metadata.get('cover_url'),
            collection_id=song_metadata.get('collection_id')
        )
        
        # Guardar en BD
        cover = Cover(
            original_song_id=request.song_id,
            voice_model=request.voice_model,
            generated_song_id=generated_song_id
        )
        
        created_cover = cover_repository.create(cover)
        logger.info(f"Created cover with ID: {created_cover.id}")
        
        return CreateCoverResponse(
            cover_id=created_cover.id,
            generated_song_id=generated_song_id,
            message="Cover creado exitosamente",
            is_new=True
        )
    
    async def get_cover(self, cover_id: UUID) -> Optional[CoverResponse]:
        cover = cover_repository.find_by_id(cover_id)
        if not cover:
            return None
        
        return CoverResponse(
            id=cover.id,
            original_song_id=cover.original_song_id,
            voice_model=cover.voice_model,
            generated_song_id=cover.generated_song_id,
            created_at=cover.created_at
        )

cover_service = CoverService()
