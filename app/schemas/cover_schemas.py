from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID

from app.core.voices import VoiceModelId

class CreateCoverRequest(BaseModel):
    song_id: str = Field(..., description="ID de la canción original en catalog")
    voice_model: VoiceModelId = Field(..., description="ID del modelo de voz a utilizar")

class VoiceModelResponse(BaseModel):
    id: str
    name: str
    language: str
    description: str

class CoverResponse(BaseModel):
    id: UUID
    original_song_id: str
    voice_model: str
    generated_song_id: str
    created_at: datetime

class CreateCoverResponse(BaseModel):
    cover_id: UUID
    generated_song_id: str
    message: str
    is_new: bool
