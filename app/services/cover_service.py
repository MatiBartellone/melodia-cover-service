"""
Servicio principal para la lógica de negocio de covers.
"""
import logging
import asyncio
from uuid import UUID
from typing import Optional
from datetime import datetime
from app.models.cover_model import Cover, CoverStatus
from app.models.voice_model import VoiceModel
from app.repositories.cover_repository import cover_repository
from app.utils.catalog_client import catalog_client
from app.utils.playback_client import playback_client
from app.services.storage_service import storage_service
from app.schemas.cover_schemas import (
    CreateCoverRequest,
    CreateCoverResponse,
    CoverResponse,
    CoverListResponse
)
from sqlmodel import Session, select
from app.core.database import engine

logger = logging.getLogger(__name__)

class CoverService:
    """Servicio para gestionar la creación y consulta de covers"""
    
    async def create_cover(self, request: CreateCoverRequest) -> CreateCoverResponse:
        """
        Crea un nuevo cover o retorna uno existente.
        
        Flujo:
        1. Verificar si ya existe un cover con esa combinación
        2. Si existe, retornar el existente
        3. Si no existe, crear registro en BD con status=pending
        4. Iniciar procesamiento en background
        5. Retornar respuesta inmediata
        
        Args:
            request: Datos para crear el cover
            
        Returns:
            CreateCoverResponse con ID y mensaje
        """
        # 1. Verificar si ya existe
        existing = cover_repository.find_by_song_and_voice(
            request.song_id,
            request.voice_model
        )
        
        if existing:
            logger.info(f"Cover already exists: {existing.id}")
            return CreateCoverResponse(
                id=existing.id,
                status=existing.status,
                message="Cover ya existe",
                generated_song_id=existing.generated_song_id
            )
        
        # 2. Validar que el modelo de voz existe
        voice = self._get_voice_model(request.voice_model)
        if not voice or not voice.enabled:
            raise ValueError(f"Modelo de voz '{request.voice_model}' no disponible")
        
        # 3. Obtener metadata de la canción original
        try:
            song_metadata = await catalog_client.get_song_metadata(request.song_id)
        except Exception as e:
            logger.error(f"Error fetching song metadata: {str(e)}")
            raise ValueError(f"No se pudo obtener información de la canción: {str(e)}")
        
        # 4. Crear registro en BD con status=pending
        cover = Cover(
            original_song_id=request.song_id,
            voice_model=request.voice_model,
            status=CoverStatus.PENDING,
            title=f"{song_metadata.get('title', 'Unknown')} ({voice.name} Cover)",
            artist_name=", ".join(song_metadata.get('artists_names', ['Unknown'])),
            cover_url=song_metadata.get('cover_url'),
            duration_ms=song_metadata.get('duration_ms')
        )
        
        created_cover = cover_repository.create(cover)
        logger.info(f"Created cover with ID: {created_cover.id}")
        
        # 5. Iniciar procesamiento en background (sin esperar)
        asyncio.create_task(self._process_cover_async(created_cover.id, song_metadata))
        
        # 6. Retornar respuesta inmediata
        return CreateCoverResponse(
            id=created_cover.id,
            status=CoverStatus.PENDING,
            message="La canción se publicará en unos minutos",
            generated_song_id=None
        )
    
    async def get_cover(self, cover_id: UUID) -> Optional[CoverResponse]:
        """
        Obtiene información de un cover por ID.
        
        Args:
            cover_id: UUID del cover
            
        Returns:
            CoverResponse o None si no existe
        """
        cover = cover_repository.find_by_id(cover_id)
        if not cover:
            return None
        
        return CoverResponse(
            id=cover.id,
            original_song_id=cover.original_song_id,
            voice_model=cover.voice_model,
            status=cover.status,
            title=cover.title,
            artist_name=cover.artist_name,
            cover_url=cover.cover_url,
            generated_song_id=cover.generated_song_id,
            asset_url=cover.asset_url,
            duration_ms=cover.duration_ms,
            error_message=cover.error_message,
            created_at=cover.created_at,
            updated_at=cover.updated_at
        )
    
    async def list_covers(
        self,
        page: int = 1,
        limit: int = 10,
        status: Optional[str] = None,
        voice_model: Optional[str] = None
    ) -> CoverListResponse:
        """
        Lista covers con paginación y filtros.
        
        Args:
            page: Número de página
            limit: Items por página
            status: Filtrar por estado (opcional)
            voice_model: Filtrar por modelo de voz (opcional)
            
        Returns:
            CoverListResponse con lista paginada
        """
        # Convertir status string a enum si se proporciona
        status_enum = None
        if status:
            try:
                status_enum = CoverStatus(status)
            except ValueError:
                pass
        
        covers, total = cover_repository.list_covers(
            page=page,
            limit=limit,
            status=status_enum,
            voice_model=voice_model
        )
        
        items = [
            CoverResponse(
                id=cover.id,
                original_song_id=cover.original_song_id,
                voice_model=cover.voice_model,
                status=cover.status,
                title=cover.title,
                artist_name=cover.artist_name,
                cover_url=cover.cover_url,
                generated_song_id=cover.generated_song_id,
                asset_url=cover.asset_url,
                duration_ms=cover.duration_ms,
                error_message=cover.error_message,
                created_at=cover.created_at,
                updated_at=cover.updated_at
            )
            for cover in covers
        ]
        
        pages = (total + limit - 1) // limit  # Ceiling division
        
        return CoverListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages
        )
    
    def _get_voice_model(self, voice_id: str) -> Optional[VoiceModel]:
        """Obtiene un modelo de voz por ID"""
        with Session(engine) as session:
            return session.get(VoiceModel, voice_id)
    
    async def _process_cover_async(self, cover_id: UUID, song_metadata: dict):
        """
        Procesa un cover en background.
        
        Este método orquesta todo el flujo:
        1. Actualizar status a PROCESSING
        2. Descargar audio original
        3. Separar voz e instrumentos (TODO: implementar con Demucs)
        4. Aplicar conversión de voz (TODO: implementar con RVC)
        5. Mezclar audio final (TODO: implementar)
        6. Subir a R2
        7. Publicar en catalog
        8. Actualizar registro con status=COMPLETED
        
        Si algo falla, actualiza status=FAILED con mensaje de error.
        """
        try:
            logger.info(f"Starting background processing for cover {cover_id}")
            
            # 1. Actualizar status a PROCESSING
            cover_repository.update_status(cover_id, CoverStatus.PROCESSING)
            
            # 2. Descargar audio original
            logger.info(f"Downloading original audio for cover {cover_id}")
            original_audio_path = await playback_client.get_song_audio(
                song_metadata.get('_id') or song_metadata.get('id')
            )
            
            # TODO: 3. Separar voz e instrumentos con Demucs
            # vocals_path, instruments_path = await audio_separator.separate(original_audio_path)
            
            # TODO: 4. Aplicar conversión de voz con RVC
            # converted_vocals_path = await voice_converter.convert(vocals_path, voice_model)
            
            # TODO: 5. Mezclar audio final
            # final_audio_path = await audio_mixer.mix(converted_vocals_path, instruments_path)
            
            # Por ahora, usar el audio original como placeholder
            final_audio_path = original_audio_path
            
            # 6. Subir a R2
            logger.info(f"Uploading processed audio to R2 for cover {cover_id}")
            asset_key, asset_url, asset_size = storage_service.upload_audio(
                final_audio_path,
                cover_id
            )
            
            # 7. Publicar en catalog
            logger.info(f"Publishing cover {cover_id} to catalog")
            cover = cover_repository.find_by_id(cover_id)
            
            generated_song_id = await catalog_client.create_song(
                title=cover.title,
                artists_ids=[song_metadata.get('artists_ids', [None])[0]] if song_metadata.get('artists_ids') else [],
                artists_names=[cover.artist_name],
                audio_file_path=final_audio_path,
                duration_ms=cover.duration_ms or 0,
                cover_url=cover.cover_url,
                collection_id=song_metadata.get('collection_id')
            )
            
            # 8. Actualizar registro con información completa
            cover_repository.update_with_generated_song(
                cover_id,
                generated_song_id,
                asset_key,
                asset_url,
                asset_size
            )
            
            logger.info(f"Successfully completed processing for cover {cover_id}")
            
        except Exception as e:
            logger.error(f"Error processing cover {cover_id}: {str(e)}")
            cover_repository.update_status(
                cover_id,
                CoverStatus.FAILED,
                error_message=str(e)
            )


# Instancia global del servicio
cover_service = CoverService()
