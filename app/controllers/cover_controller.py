"""
Controlador para manejar las peticiones HTTP relacionadas con covers.
"""
import logging
from uuid import UUID
from typing import Optional
from fastapi import HTTPException, status
from app.services.cover_service import cover_service
from app.schemas.cover_schemas import (
    CreateCoverRequest,
    CreateCoverResponse,
    CoverResponse,
    CoverListResponse,
    VoiceModelResponse
)
from app.models.voice_model import VoiceModel
from sqlmodel import Session, select
from app.core.database import engine

logger = logging.getLogger(__name__)

class CoverController:
    """Controlador para endpoints de covers"""
    
    async def create_cover(self, request: CreateCoverRequest) -> CreateCoverResponse:
        """
        Maneja la creación de un nuevo cover.
        
        Args:
            request: Datos del cover a crear
            
        Returns:
            CreateCoverResponse
            
        Raises:
            HTTPException: Si hay errores de validación
        """
        try:
            return await cover_service.create_cover(request)
        except ValueError as e:
            logger.warning(f"Validation error creating cover: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error creating cover: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al crear el cover"
            )
    
    async def get_cover(self, cover_id: UUID) -> CoverResponse:
        """
        Obtiene información de un cover por ID.
        
        Args:
            cover_id: UUID del cover
            
        Returns:
            CoverResponse
            
        Raises:
            HTTPException: Si el cover no existe
        """
        cover = await cover_service.get_cover(cover_id)
        if not cover:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cover {cover_id} no encontrado"
            )
        return cover
    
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
            status: Filtrar por estado
            voice_model: Filtrar por modelo de voz
            
        Returns:
            CoverListResponse
        """
        if page < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Page debe ser mayor a 0"
            )
        
        if limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Limit debe estar entre 1 y 100"
            )
        
        return await cover_service.list_covers(
            page=page,
            limit=limit,
            status=status,
            voice_model=voice_model
        )
    
    def list_voices(self) -> list[VoiceModelResponse]:
        """
        Lista todas las voces disponibles.
        
        Returns:
            Lista de VoiceModelResponse
        """
        with Session(engine) as session:
            statement = select(VoiceModel).where(VoiceModel.enabled == True)
            voices = session.exec(statement).all()
            
            return [
                VoiceModelResponse(
                    id=voice.id,
                    name=voice.name,
                    language=voice.language,
                    enabled=voice.enabled,
                    description=voice.description
                )
                for voice in voices
            ]


# Instancia global del controlador
cover_controller = CoverController()
