from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.cover_model import CoverStatus

# ============================================================================
# Request Schemas
# ============================================================================

class CreateCoverRequest(BaseModel):
    """Schema para crear un nuevo cover"""
    song_id: str = Field(..., description="ID de la canción original en catalog")
    voice_model: str = Field(..., description="ID del modelo de voz a utilizar (peppa_pig, freddy_mercury, homero_simpson)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "song_id": "507f1f77bcf86cd799439011",
                "voice_model": "peppa_pig"
            }
        }

# ============================================================================
# Response Schemas
# ============================================================================

class VoiceModelResponse(BaseModel):
    """Schema para información de un modelo de voz"""
    id: str
    name: str
    language: str
    enabled: bool
    description: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "peppa_pig",
                "name": "Peppa Pig (Español Latino)",
                "language": "es_LA",
                "enabled": True,
                "description": "Voz de Peppa Pig en español latino"
            }
        }

class CoverResponse(BaseModel):
    """Schema para respuesta de un cover"""
    id: UUID
    original_song_id: str
    voice_model: str
    status: CoverStatus
    title: str
    artist_name: str
    cover_url: Optional[str] = None
    generated_song_id: Optional[str] = None
    asset_url: Optional[str] = None
    duration_ms: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "original_song_id": "507f1f77bcf86cd799439011",
                "voice_model": "peppa_pig",
                "status": "completed",
                "title": "Bohemian Rhapsody (Peppa Pig Cover)",
                "artist_name": "Queen",
                "cover_url": "https://example.com/cover.jpg",
                "generated_song_id": "507f1f77bcf86cd799439012",
                "asset_url": "https://covers.melodia.com/covers/550e8400-e29b-41d4-a716-446655440000.mp3",
                "duration_ms": 354000,
                "error_message": None,
                "created_at": "2025-11-27T02:00:00Z",
                "updated_at": "2025-11-27T02:05:30Z"
            }
        }

class CreateCoverResponse(BaseModel):
    """Schema para respuesta al crear un cover"""
    id: UUID
    status: CoverStatus
    message: str
    generated_song_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "status": "pending",
                    "message": "La canción se publicará en unos minutos",
                    "generated_song_id": None
                },
                {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "status": "completed",
                    "message": "Cover ya existe",
                    "generated_song_id": "507f1f77bcf86cd799439012"
                }
            ]
        }

class CoverListResponse(BaseModel):
    """Schema para lista paginada de covers"""
    items: list[CoverResponse]
    total: int
    page: int
    limit: int
    pages: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "original_song_id": "507f1f77bcf86cd799439011",
                        "voice_model": "peppa_pig",
                        "status": "completed",
                        "title": "Bohemian Rhapsody (Peppa Pig Cover)",
                        "artist_name": "Queen",
                        "cover_url": "https://example.com/cover.jpg",
                        "generated_song_id": "507f1f77bcf86cd799439012",
                        "asset_url": "https://covers.melodia.com/covers/550e8400-e29b-41d4-a716-446655440000.mp3",
                        "duration_ms": 354000,
                        "error_message": None,
                        "created_at": "2025-11-27T02:00:00Z",
                        "updated_at": "2025-11-27T02:05:30Z"
                    }
                ],
                "total": 1,
                "page": 1,
                "limit": 10,
                "pages": 1
            }
        }
