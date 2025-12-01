import logging
from uuid import UUID
from fastapi import BackgroundTasks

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
    
    async def create_cover(self, request: CreateCoverRequest, background_tasks: BackgroundTasks) -> CreateCoverResponse:
        return await cover_service.create_cover(request, background_tasks)
    
    async def get_cover(self, cover_id: UUID) -> CoverResponse:
        return await cover_service.get_cover(cover_id)
    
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
