"""
Repositorio para operaciones de base de datos relacionadas con covers.
"""
from sqlmodel import Session, select
from typing import Optional, List
from uuid import UUID
from app.models.cover_model import Cover, CoverStatus
from app.core.database import engine

class CoverRepository:
    """Repositorio para acceso a datos de covers"""
    
    def find_by_song_and_voice(self, song_id: str, voice_model: str) -> Optional[Cover]:
        """
        Busca un cover existente por canción y modelo de voz.
        
        Args:
            song_id: ID de la canción original
            voice_model: ID del modelo de voz
            
        Returns:
            Cover si existe, None si no
        """
        with Session(engine) as session:
            statement = select(Cover).where(
                Cover.original_song_id == song_id,
                Cover.voice_model == voice_model
            )
            return session.exec(statement).first()
    
    def find_by_id(self, cover_id: UUID) -> Optional[Cover]:
        """
        Busca un cover por su ID.
        
        Args:
            cover_id: UUID del cover
            
        Returns:
            Cover si existe, None si no
        """
        with Session(engine) as session:
            return session.get(Cover, cover_id)
    
    def create(self, cover: Cover) -> Cover:
        """
        Crea un nuevo cover en la base de datos.
        
        Args:
            cover: Objeto Cover a crear
            
        Returns:
            Cover creado con ID asignado
        """
        with Session(engine) as session:
            session.add(cover)
            session.commit()
            session.refresh(cover)
            return cover
    
    def update_status(
        self,
        cover_id: UUID,
        status: CoverStatus,
        error_message: Optional[str] = None
    ) -> Optional[Cover]:
        """
        Actualiza el estado de un cover.
        
        Args:
            cover_id: UUID del cover
            status: Nuevo estado
            error_message: Mensaje de error si aplica
            
        Returns:
            Cover actualizado o None si no existe
        """
        with Session(engine) as session:
            cover = session.get(Cover, cover_id)
            if not cover:
                return None
            
            cover.status = status
            if error_message:
                cover.error_message = error_message
            
            session.add(cover)
            session.commit()
            session.refresh(cover)
            return cover
    
    def update_with_generated_song(
        self,
        cover_id: UUID,
        generated_song_id: str,
        asset_key: str,
        asset_url: str,
        asset_size: int
    ) -> Optional[Cover]:
        """
        Actualiza un cover con la información de la canción generada.
        
        Args:
            cover_id: UUID del cover
            generated_song_id: ID de la canción en catalog
            asset_key: Clave del archivo en R2
            asset_url: URL pública del audio
            asset_size: Tamaño del archivo en bytes
            
        Returns:
            Cover actualizado o None si no existe
        """
        with Session(engine) as session:
            cover = session.get(Cover, cover_id)
            if not cover:
                return None
            
            cover.generated_song_id = generated_song_id
            cover.asset_key = asset_key
            cover.asset_url = asset_url
            cover.asset_size = asset_size
            cover.status = CoverStatus.COMPLETED
            
            session.add(cover)
            session.commit()
            session.refresh(cover)
            return cover
    
    def list_covers(
        self,
        page: int = 1,
        limit: int = 10,
        status: Optional[CoverStatus] = None,
        voice_model: Optional[str] = None
    ) -> tuple[List[Cover], int]:
        """
        Lista covers con paginación y filtros opcionales.
        
        Args:
            page: Número de página (1-indexed)
            limit: Cantidad de items por página
            status: Filtrar por estado (opcional)
            voice_model: Filtrar por modelo de voz (opcional)
            
        Returns:
            Tupla con (lista de covers, total de items)
        """
        with Session(engine) as session:
            # Construir query base
            statement = select(Cover)
            
            # Aplicar filtros
            if status:
                statement = statement.where(Cover.status == status)
            if voice_model:
                statement = statement.where(Cover.voice_model == voice_model)
            
            # Contar total
            count_statement = select(Cover)
            if status:
                count_statement = count_statement.where(Cover.status == status)
            if voice_model:
                count_statement = count_statement.where(Cover.voice_model == voice_model)
            
            total = len(session.exec(count_statement).all())
            
            # Aplicar paginación
            offset = (page - 1) * limit
            statement = statement.offset(offset).limit(limit)
            
            # Ordenar por fecha de creación (más recientes primero)
            statement = statement.order_by(Cover.created_at.desc())
            
            covers = session.exec(statement).all()
            return list(covers), total


# Instancia global del repositorio
cover_repository = CoverRepository()
