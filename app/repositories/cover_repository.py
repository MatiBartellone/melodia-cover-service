from sqlmodel import Session, select
from typing import Optional
from uuid import UUID
from app.models.cover_model import Cover
from app.core.database import engine

class CoverRepository:
    
    def find_by_song_and_voice(self, song_id: str, voice_model: str) -> Optional[Cover]:
        with Session(engine) as session:
            statement = select(Cover).where(
                Cover.original_song_id == song_id,
                Cover.voice_model == voice_model
            )
            return session.exec(statement).first()
    
    def find_by_id(self, cover_id: UUID) -> Optional[Cover]:
        with Session(engine) as session:
            return session.get(Cover, cover_id)
    
    def create(self, cover: Cover) -> Cover:
        with Session(engine) as session:
            session.add(cover)
            session.commit()
            session.refresh(cover)
            return cover

cover_repository = CoverRepository()
