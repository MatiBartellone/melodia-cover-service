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
from app.services.audio.voice_converter import voice_converter
from app.services.audio.mixer import audio_mixer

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
            
            logger.info(f"[STEP 3/6] Processing audio (separation, voice conversion, mixing)...")
            final_audio_path = await self._process_audio(song_metadata, request.voice_model)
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

    async def _process_audio(self, song_metadata: dict, voice_model: str) -> str:
        """
        Process audio: separate, convert voice, and mix.
        
        Steps:
        1. Download original audio
        2. Separate vocals and instrumental
        3. Convert vocals using RVC model
        4. Mix converted vocals with instrumental
        5. Convert to MP3
        
        Returns:
            Path to the final processed audio (MP3)
        """
        original_audio_path = await catalog_client.get_song_audio(
            song_metadata.get('_id') or song_metadata.get('id')
        )
        
        # Step 1: Separate audio
        logger.info(f"[3.1] Separating audio: {original_audio_path}")
        vocals_path, instrumental_path = self.separator.separate(original_audio_path)
        logger.info(f"[3.1] ✓ Audio separated")
        logger.info(f"      Vocals: {vocals_path}")
        logger.info(f"      Instrumental: {instrumental_path}")
        
        # Step 2: Convert vocals using RVC model
        voice_info = get_voice_model(voice_model)
        if not voice_info:
            raise InvalidCoverDataException(f"Voice model not found: {voice_model}")
        
        model_path = voice_info['model_path']
        index_path = voice_info['index_path']
        conversion_params = voice_info['conversion_params']
        
        # Create path for converted vocals
        import os
        vocals_converted_path = vocals_path.replace('.wav', '_converted.wav')
        
        logger.info(f"[3.2] Converting vocals with voice model: {voice_info['name']}")
        logger.info(f"      Model: {model_path}")
        logger.info(f"      Index: {index_path}")
        logger.info(f"      Conversion params:")
        logger.info(f"        - pitch_shift: {conversion_params['pitch_shift']}")
        logger.info(f"        - index_rate: {conversion_params['index_rate']}")
        logger.info(f"        - filter_radius: {conversion_params['filter_radius']}")
        logger.info(f"        - rms_mix_rate: {conversion_params['rms_mix_rate']}")
        logger.info(f"        - protect: {conversion_params['protect']}")
        
        try:
            voice_converter.convert(
                input_audio_path=vocals_path,
                model_path=model_path,
                index_path=index_path,
                output_path=vocals_converted_path,
                pitch_shift=conversion_params['pitch_shift'],
                index_rate=conversion_params['index_rate'],
                filter_radius=conversion_params['filter_radius'],
                rms_mix_rate=conversion_params['rms_mix_rate'],
                protect=conversion_params['protect']
            )
            logger.info(f"[3.2] ✓ Vocals converted: {vocals_converted_path}")
        except Exception as e:
            logger.error(f"[3.2] ✗ Voice conversion failed: {str(e)}")
            raise RuntimeError(f"Voice conversion failed: {str(e)}")
        
        # Step 3: Mix converted vocals with instrumental
        mixed_path = vocals_path.replace('.wav', '_mixed.wav')
        
        logger.info(f"[3.3] Mixing converted vocals with instrumental")
        try:
            audio_mixer.mix(
                vocals_path=vocals_converted_path,
                instrumental_path=instrumental_path,
                output_path=mixed_path,
                vocals_volume=0.0,  # No volume adjustment
                instrumental_volume=-1.0,  # Slightly lower instrumental
                output_format="wav"
            )
            logger.info(f"[3.3] ✓ Audio mixed: {mixed_path}")
        except Exception as e:
            logger.error(f"[3.3] ✗ Mixing failed: {str(e)}")
            raise RuntimeError(f"Mixing failed: {str(e)}")
        
        # Step 4: Convert to MP3 to reduce file size
        from pydub import AudioSegment
        
        logger.info(f"[3.4] Converting WAV to MP3 to reduce file size...")
        mp3_path = mixed_path.replace('.wav', '.mp3')
        audio = AudioSegment.from_wav(mixed_path)
        audio.export(mp3_path, format='mp3', bitrate='192k')
        
        # Clean up intermediate files to save space
        logger.info(f"[3.5] Cleaning up intermediate files...")
        for temp_file in [vocals_path, vocals_converted_path, instrumental_path, mixed_path]:
            if os.path.exists(temp_file):
                os.remove(temp_file)
                logger.info(f"      Removed: {temp_file}")
        
        mp3_size_mb = os.path.getsize(mp3_path) / (1024 * 1024)
        logger.info(f"[3.6] ✓ Final audio ready: {mp3_path} ({mp3_size_mb:.2f} MB)")
        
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
