from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID

class CreateCoverRequest(BaseModel):
    song_id: str = Field(..., description="ID de la canción original en catalog")
    voice_model: str = Field(..., description="ID del modelo de voz a utilizar (peppa_pig, freddy_mercury, homero_simpson)")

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
