import logging
from uuid import UUID, uuid4
from typing import Optional
from fastapi import BackgroundTasks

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
from app.services.audio.separator import AudioSeparator

logger = logging.getLogger(__name__)

class CoverService:
    def __init__(self):
        self.separator = AudioSeparator()
    
    async def create_cover(self, request: CreateCoverRequest, background_tasks: BackgroundTasks) -> CreateCoverResponse:
        existing = self._check_existing_cover(request.song_id, request.voice_model)
        if existing:
            return self._build_existing_response(existing)
        
        # Iniciar procesamiento en segundo plano
        background_tasks.add_task(self._process_cover_task, request)
        
        return CreateCoverResponse(
            cover_id="pending",
            generated_song_id="pending",
            message="El cover se está creando en segundo plano. Estará listo en unos minutos.",
            is_new=True
        )

    async def _process_cover_task(self, request: CreateCoverRequest):
        try:
            logger.info(f"[STEP 1/6] Starting background processing for song {request.song_id} with voice {request.voice_model}")
            
            logger.info(f"[STEP 2/6] Fetching song metadata...")
            song_metadata = await self._get_song_metadata(request.song_id)
            logger.info(f"[STEP 2/6] ✓ Metadata fetched: {song_metadata.get('title')}")
            
            logger.info(f"[STEP 3/6] Processing audio (separation)...")
            final_audio_path = await self._process_audio(song_metadata)
            logger.info(f"[STEP 3/6] ✓ Audio processed: {final_audio_path}")
            
            logger.info(f"[STEP 4/6] Uploading to R2...")
            self._upload_audio(final_audio_path)
            logger.info(f"[STEP 4/6] ✓ Uploaded to R2")
            
            logger.info(f"[STEP 5/6] Publishing to catalog...")
            generated_song_id = await self._publish_to_catalog(song_metadata, request.voice_model, final_audio_path)
            logger.info(f"[STEP 5/6] ✓ Published to catalog: {generated_song_id}")
            
            logger.info(f"[STEP 6/6] Saving cover record...")
            self._save_cover(request.song_id, request.voice_model, generated_song_id)
            logger.info(f"[STEP 6/6] ✓ Cover saved")
            
            logger.info(f"✅ Background processing completed for song {request.song_id}")
            
        except Exception as e:
            logger.error(f"Error in background processing for song {request.song_id}: {str(e)}")
            # Aquí se podría implementar lógica para notificar el fallo o guardar un estado de error


    def _check_existing_cover(self, song_id: str, voice_model: str) -> Optional[Cover]:
        return cover_repository.find_by_song_and_voice(song_id, voice_model)

    def _build_existing_response(self, cover: Cover) -> CreateCoverResponse:
        logger.info(f"Cover already exists: {cover.id}")
        return CreateCoverResponse(
            cover_id=cover.generated_song_id,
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
        
        logger.info(f"Separating audio: {original_audio_path}")
        vocals_path, instrumental_path = self.separator.separate(original_audio_path)
        
        logger.info(f"Audio separated. Vocals: {vocals_path}, Instrumental: {instrumental_path}")
        
        # Convert WAV to MP3 to reduce file size (WAV can be 30-40MB, MP3 will be 3-5MB)
        from pydub import AudioSegment
        import os
        
        logger.info(f"Converting WAV to MP3 to reduce file size...")
        mp3_path = vocals_path.replace('.wav', '.mp3')
        audio = AudioSegment.from_wav(vocals_path)
        audio.export(mp3_path, format='mp3', bitrate='192k')
        
        # Remove WAV file to save space
        os.remove(vocals_path)
        
        wav_size_mb = os.path.getsize(vocals_path) / (1024 * 1024) if os.path.exists(vocals_path) else 0
        mp3_size_mb = os.path.getsize(mp3_path) / (1024 * 1024)
        logger.info(f"✓ Converted to MP3: {mp3_path} ({mp3_size_mb:.2f} MB, was {wav_size_mb:.2f} MB)")
        
        # Por ahora, para verificar la separación, devolvemos las voces (acapella)
        # En el futuro, aquí iría la transformación de voz y la mezcla
        return mp3_path

    def _upload_audio(self, audio_path: str):
        # Subir a R2
        logger.info(f"Uploading processed audio to R2")
        storage_service.upload_audio(
            audio_path,
            uuid4()  # Temporary UUID for storage
        )

    async def _publish_to_catalog(self, song_metadata: dict, voice_model: str, audio_path: str) -> str:
        voice_info = get_voice_model(voice_model)
        
        # Log file size for debugging
        import os
        file_size_mb = os.path.getsize(audio_path) / (1024 * 1024)
        logger.info(f"📊 Audio file size: {file_size_mb:.2f} MB")
        logger.info(f"📤 Uploading to catalog-service...")
        
        # Publicar en catalog
        logger.info(f"Publishing cover to catalog")
        return await catalog_client.create_song(
            title=f"{song_metadata.get('title', 'Unknown')}. COVER IA ({voice_info['name']})",
            artists_ids=["2e673e9e-3312-4619-a58f-e05388be6d6b"],
            artists_names=["Melodia AI"],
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
