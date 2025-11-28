from fastapi import APIRouter, BackgroundTasks
from uuid import UUID
from app.controllers.cover_controller import cover_controller
from app.schemas.cover_schemas import (
    CreateCoverRequest,
    CreateCoverResponse,
    CoverResponse,
    VoiceModelResponse
)

router = APIRouter(prefix="/api/v1", tags=["covers"])

@router.post(
    "/covers",
    response_model=CreateCoverResponse,
    status_code=201,
    summary="Crear un nuevo cover",
    description="Crea un cover de una canción con una voz de IA. Si la combinación ya existe, retorna el cover existente."
)
async def create_cover(request: CreateCoverRequest, background_tasks: BackgroundTasks):
    return await cover_controller.create_cover(request, background_tasks)

@router.get(
    "/covers/{cover_id}",
    response_model=CoverResponse,
    summary="Obtener información de un cover",
    description="Obtiene la información completa de un cover por su ID."
)
async def get_cover(cover_id: UUID):
    return await cover_controller.get_cover(cover_id)

@router.get(
    "/voices",
    response_model=list[VoiceModelResponse],
    summary="Listar voces disponibles",
    description="Lista todas las voces de IA disponibles para crear covers."
)
def list_voices():
    return cover_controller.list_voices()

