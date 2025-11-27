from sqlmodel import SQLModel, Field, UniqueConstraint
from datetime import datetime
from uuid import UUID, uuid4

class Cover(SQLModel, table=True):
    __tablename__ = "covers"
    __table_args__ = (
        UniqueConstraint('original_song_id', 'voice_model', name='unique_song_voice'),
    )
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    original_song_id: str = Field(index=True)
    voice_model: str = Field(index=True)
    generated_song_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
