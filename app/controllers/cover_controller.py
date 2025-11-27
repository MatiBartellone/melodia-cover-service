import logging
from uuid import UUID
from fastapi import HTTPException, status
from app.services.cover_service import cover_service
from app.schemas.cover_schemas import (
    CreateCoverRequest,
    CreateCoverResponse,
    CoverResponse,
    VoiceModelResponse
)
from app.core.voices import list_voice_models

logger = logging.getLogger(__name__)

class CoverController:
    
    async def create_cover(self, request: CreateCoverRequest) -> CreateCoverResponse:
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
        cover = await cover_service.get_cover(cover_id)
        if not cover:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cover {cover_id} no encontrado"
            )
        return cover
    
    def list_voices(self) -> list[VoiceModelResponse]:
        voices = list_voice_models()
        return [
            VoiceModelResponse(
                id=voice['id'],
                name=voice['name'],
                language=voice['language'],
                description=voice['description']
            )
            for voice in voices
        ]

cover_controller = CoverController()
