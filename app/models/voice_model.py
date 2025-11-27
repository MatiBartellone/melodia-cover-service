from sqlmodel import SQLModel, Field
from typing import Optional

class VoiceModel(SQLModel, table=True):
    """
    Modelo para configuración de voces disponibles.
    """
    __tablename__ = "voice_models"
    
    # Primary key
    id: str = Field(primary_key=True, description="Identificador único de la voz (peppa_pig, freddy_mercury, etc.)")
    
    # Información de la voz
    name: str = Field(description="Nombre descriptivo de la voz")
    model_path: str = Field(description="Ruta al archivo del modelo pre-entrenado (.pth)")
    language: str = Field(description="Código de idioma (es_LA, en, etc.)")
    enabled: bool = Field(default=True, description="Si la voz está activa y disponible")
    
    # Metadata opcional
    description: Optional[str] = Field(default=None, description="Descripción adicional de la voz")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "peppa_pig",
                "name": "Peppa Pig (Español Latino)",
                "model_path": "/app/models/peppa_pig.pth",
                "language": "es_LA",
                "enabled": True,
                "description": "Voz de Peppa Pig en español latino"
            }
        }
