"""
Router para los endpoints de la API v1 de covers.
"""
from fastapi import APIRouter, Depends, Query
from uuid import UUID
from typing import Optional
from app.controllers.cover_controller import cover_controller
from app.schemas.cover_schemas import (
    CreateCoverRequest,
    CreateCoverResponse,
    CoverResponse,
    CoverListResponse,
    VoiceModelResponse
)
from app.core.security import verify_token

router = APIRouter(prefix="/api/v1", tags=["covers"])

@router.post(
    "/covers",
    response_model=CreateCoverResponse,
    status_code=201,
    summary="Crear un nuevo cover",
    description="Crea un cover de una canción con una voz de IA. Si la combinación ya existe, retorna el cover existente."
)
async def create_cover(
    request: CreateCoverRequest,
    token_payload: dict = Depends(verify_token)
):
    """
    Crea un nuevo cover de una canción con una voz de IA.
    
    - **song_id**: ID de la canción original en catalog
    - **voice_model**: Modelo de voz a utilizar (peppa_pig, freddy_mercury, homero_simpson)
    
    Si la combinación de canción + voz ya existe, retorna el cover existente.
    Si no existe, crea uno nuevo y retorna un mensaje indicando que se publicará en unos minutos.
    """
    return await cover_controller.create_cover(request)


@router.get(
    "/covers/{cover_id}",
    response_model=CoverResponse,
    summary="Obtener información de un cover",
    description="Obtiene la información completa de un cover por su ID."
)
async def get_cover(
    cover_id: UUID,
    token_payload: dict = Depends(verify_token)
):
    """
    Obtiene información completa de un cover.
    
    - **cover_id**: UUID del cover
    
    Retorna toda la información del cover incluyendo estado, URLs, metadata, etc.
    """
    return await cover_controller.get_cover(cover_id)


@router.get(
    "/covers",
    response_model=CoverListResponse,
    summary="Listar covers",
    description="Lista todos los covers con paginación y filtros opcionales."
)
async def list_covers(
    page: int = Query(1, ge=1, description="Número de página"),
    limit: int = Query(10, ge=1, le=100, description="Items por página"),
    status: Optional[str] = Query(None, description="Filtrar por estado (pending, processing, completed, failed)"),
    voice_model: Optional[str] = Query(None, description="Filtrar por modelo de voz"),
    token_payload: dict = Depends(verify_token)
):
    """
    Lista covers con paginación y filtros.
    
    - **page**: Número de página (default: 1)
    - **limit**: Items por página (default: 10, max: 100)
    - **status**: Filtrar por estado (opcional)
    - **voice_model**: Filtrar por modelo de voz (opcional)
    
    Retorna una lista paginada de covers ordenados por fecha de creación (más recientes primero).
    """
    return await cover_controller.list_covers(
        page=page,
        limit=limit,
        status=status,
        voice_model=voice_model
    )


@router.get(
    "/voices",
    response_model=list[VoiceModelResponse],
    summary="Listar voces disponibles",
    description="Lista todas las voces de IA disponibles para crear covers."
)
def list_voices():
    """
    Lista todas las voces disponibles.
    
    Retorna información de cada voz incluyendo:
    - ID del modelo
    - Nombre descriptivo
    - Idioma
    - Si está habilitada
    """
    return cover_controller.list_voices()
