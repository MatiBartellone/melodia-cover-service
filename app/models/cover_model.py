from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum

class CoverStatus(str, Enum):
    """Estados posibles de un cover"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Cover(SQLModel, table=True):
    """
    Modelo para almacenar información de covers de canciones.
    Similar a la estructura de Song en catalog-service.
    """
    __tablename__ = "covers"
    
    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    
    # Relación con canción original
    original_song_id: str = Field(index=True, description="ID de la canción original en catalog")
    
    # Modelo de voz utilizado
    voice_model: str = Field(index=True, description="ID del modelo de voz (peppa_pig, freddy_mercury, homero_simpson)")
    
    # Estado del procesamiento
    status: CoverStatus = Field(default=CoverStatus.PENDING, index=True)
    
    # Metadata de la canción
    title: str = Field(description="Título del cover")
    artist_name: str = Field(description="Nombre del artista original")
    cover_url: Optional[str] = Field(default=None, description="URL de la portada (heredada de la canción original)")
    
    # ID de la canción generada en catalog (nullable hasta que se publique)
    generated_song_id: Optional[str] = Field(default=None, index=True, description="ID de la canción publicada en catalog")
    
    # Asset information (similar a Song en catalog)
    asset_key: Optional[str] = Field(default=None, description="Clave del archivo en R2")
    asset_url: Optional[str] = Field(default=None, description="URL pública del audio en R2")
    asset_size: Optional[int] = Field(default=None, description="Tamaño del archivo en bytes")
    
    # Duración del audio
    duration_ms: Optional[int] = Field(default=None, description="Duración en milisegundos")
    
    # Error handling
    error_message: Optional[str] = Field(default=None, description="Mensaje de error si el procesamiento falla")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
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
                "asset_key": "covers/550e8400-e29b-41d4-a716-446655440000.mp3",
                "asset_url": "https://covers.melodia.com/covers/550e8400-e29b-41d4-a716-446655440000.mp3",
                "asset_size": 5242880,
                "duration_ms": 354000,
                "error_message": None,
                "created_at": "2025-11-27T02:00:00Z",
                "updated_at": "2025-11-27T02:05:30Z"
            }
        }
