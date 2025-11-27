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
):
    return await cover_controller.create_cover(request)


@router.get(
    "/covers/{cover_id}",
    response_model=CoverResponse,
    summary="Obtener información de un cover",
    description="Obtiene la información completa de un cover por su ID."
)
async def get_cover(
    cover_id: UUID,
):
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
):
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
    return cover_controller.list_voices()
