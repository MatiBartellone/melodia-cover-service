import logging
from uuid import UUID, uuid4
from typing import Optional

from app.models.cover_model import Cover
from app.repositories.cover_repository import cover_repository
from app.utils.catalog_client import catalog_client

from app.services.storage_service import storage_service
from app.schemas.cover_schemas import (
    CreateCoverRequest,
    CreateCoverResponse,
    CoverResponse
)
from app.core.voices import get_voice_model

from app.errors.exceptions import InvalidCoverDataException, CoverNotFoundException

logger = logging.getLogger(__name__)

class CoverService:
    
    async def create_cover(self, request: CreateCoverRequest) -> CreateCoverResponse:
        existing = self._check_existing_cover(request.song_id, request.voice_model)
        if existing:
            return self._build_existing_response(existing)
        
        song_metadata = await self._get_song_metadata(request.song_id)
        
        logger.info(f"Processing cover for song {request.song_id} with voice {request.voice_model}")
        
        final_audio_path = await self._process_audio(song_metadata)
        
        self._upload_audio(final_audio_path)
        
        generated_song_id = await self._publish_to_catalog(song_metadata, request.voice_model, final_audio_path)
        
        cover = self._save_cover(request.song_id, request.voice_model, generated_song_id)
        
        return CreateCoverResponse(
            cover_id=cover.id,
            generated_song_id=generated_song_id,
            message="Cover creado exitosamente",
            is_new=True
        )

    def _check_existing_cover(self, song_id: str, voice_model: str) -> Optional[Cover]:
        return cover_repository.find_by_song_and_voice(song_id, voice_model)

    def _build_existing_response(self, cover: Cover) -> CreateCoverResponse:
        logger.info(f"Cover already exists: {cover.id}")
        return CreateCoverResponse(
            cover_id=cover.id,
            generated_song_id=cover.generated_song_id,
            message="Cover ya existe",
            is_new=False
        )



    async def _get_song_metadata(self, song_id: str) -> dict:
        try:
            return await catalog_client.get_song_metadata(song_id)
        except Exception as e:
            logger.error(f"Error fetching song metadata: {str(e)}")
            raise InvalidCoverDataException(f"No se pudo obtener información de la canción: {str(e)}")

    async def _process_audio(self, song_metadata: dict) -> str:
        original_audio_path = await catalog_client.get_song_audio(
            song_metadata.get('_id') or song_metadata.get('id')
        )
        # TODO: Implementar procesamiento de audio con Demucs + RVC
        # Por ahora usar el audio original como placeholder
        return original_audio_path

    def _upload_audio(self, audio_path: str):
        # Subir a R2
        logger.info(f"Uploading processed audio to R2")
        storage_service.upload_audio(
            audio_path,
            uuid4()  # Temporary UUID for storage
        )

    async def _publish_to_catalog(self, song_metadata: dict, voice_model: str, audio_path: str) -> str:
        voice_info = get_voice_model(voice_model)
        # Publicar en catalog
        logger.info(f"Publishing cover to catalog")
        return await catalog_client.create_song(
            title=f"{song_metadata.get('title', 'Unknown')}. COVER IA ({voice_info['name']})",
            artists_ids=song_metadata.get('artists_ids', []),
            artists_names=song_metadata.get('artists_names', ['Unknown']),
            audio_file_path=audio_path,
            collection_id=voice_info['collection_id'],
            regions=song_metadata.get('regions')
        )

    def _save_cover(self, song_id: str, voice_model: str, generated_song_id: str) -> Cover:
        # Guardar en BD
        cover = Cover(
            original_song_id=song_id,
            voice_model=voice_model,
            generated_song_id=generated_song_id
        )
        
        created_cover = cover_repository.create(cover)
        logger.info(f"Created cover with ID: {created_cover.id}")
        return created_cover
    
    async def get_cover(self, cover_id: UUID) -> CoverResponse:
        cover = cover_repository.find_by_id(cover_id)
        if not cover:
            raise CoverNotFoundException(f"Cover {cover_id} no encontrado")
        
        return CoverResponse(
            id=cover.id,
            original_song_id=cover.original_song_id,
            voice_model=cover.voice_model,
            generated_song_id=cover.generated_song_id,
            created_at=cover.created_at
        )

cover_service = CoverService()
