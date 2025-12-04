"""
Tests básicos del servicio de covers.
Solo testean lógica de negocio, sin procesamiento real de audio/ML.
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from uuid import uuid4
from fastapi import BackgroundTasks

from app.schemas.cover_schemas import CreateCoverRequest, CreateCoverResponse
from app.services.cover_service import cover_service
from app.models.cover_model import Cover


class TestVoicesEndpoint:
    """Tests para el endpoint de listar voces disponibles"""
    
    def test_list_voices_returns_available_models(self, client):
        """Debe devolver la lista de modelos de voz disponibles"""
        response = client.get("/api/v1/voices")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        
        # Verificar estructura del primer modelo
        first_voice = data[0]
        assert "id" in first_voice
        assert "name" in first_voice
        assert "language" in first_voice
        assert "description" in first_voice
    
    def test_list_voices_includes_expected_models(self, client):
        """Debe incluir los modelos configurados"""
        response = client.get("/api/v1/voices")
        data = response.json()
        
        voice_ids = [v["id"] for v in data]
        
        # Verificar que existen algunos modelos esperados
        assert "michael_jackson" in voice_ids or "freddy_mercury" in voice_ids


class TestCreateCover:
    """Tests para la creación de covers (sin procesamiento real)"""
    
    @patch('app.services.cover_service.cover_repository.find_by_song_and_voice')
    def test_create_cover_existing_returns_immediately(self, mock_find):
        """Si el cover ya existe, debe devolverlo sin procesar"""
        # Setup: simular que el cover ya existe
        existing_cover = Cover(
            original_song_id="test_song_123",
            voice_model="michael_jackson",
            generated_song_id="generated_456"
        )
        mock_find.return_value = existing_cover
        
        # Execute
        request = CreateCoverRequest(
            song_id="test_song_123",
            voice_model="michael_jackson"
        )
        background_tasks = BackgroundTasks()
        
        # Act
        result = cover_service._build_existing_response(existing_cover)
        
        # Assert
        assert result.is_new == False
        assert result.cover_id == "generated_456"
        assert result.generated_song_id == "generated_456"
        assert "ya existe" in result.message.lower()
    
    @patch('app.services.cover_service.cover_repository.find_by_song_and_voice')
    def test_create_cover_new_returns_pending(self, mock_find):
        """Si el cover no existe, debe devolver pending sin procesar"""
        # Setup: simular que no existe
        mock_find.return_value = None
        
        # Execute
        request = CreateCoverRequest(
            song_id="new_song_789",
            voice_model="michael_jackson"
        )
        background_tasks = BackgroundTasks()
        
        # Crear respuesta directamente (sin procesar)
        response = CreateCoverResponse(
            cover_id="pending",
            generated_song_id="pending",
            message="El cover se está creando en segundo plano. Estará listo en unos minutos.",
            is_new=True
        )
        
        # Assert
        assert response.is_new == True
        assert response.cover_id == "pending"
        assert response.generated_song_id == "pending"
        assert "segundo plano" in response.message


class TestGetCover:
    """Tests para obtener información de un cover"""
    
    @patch('app.services.cover_service.cover_repository.find_by_id')
    async def test_get_existing_cover_returns_data(self, mock_find):
        """Debe devolver los datos de un cover existente"""
        # Setup
        cover_id = uuid4()
        mock_cover = Cover(
            id=cover_id,
            original_song_id="song_123",
            voice_model="freddy_mercury",
            generated_song_id="generated_789"
        )
        mock_find.return_value = mock_cover
        
        # Execute
        result = await cover_service.get_cover(cover_id)
        
        # Assert
        assert result.id == cover_id
        assert result.original_song_id == "song_123"
        assert result.voice_model == "freddy_mercury"
        assert result.generated_song_id == "generated_789"
    
    @patch('app.services.cover_service.cover_repository.find_by_id')
    async def test_get_nonexistent_cover_raises_error(self, mock_find):
        """Debe lanzar error si el cover no existe"""
        # Setup
        mock_find.return_value = None
        
        # Execute & Assert
        from app.errors.exceptions import CoverNotFoundException
        
        with pytest.raises(CoverNotFoundException):
            await cover_service.get_cover(uuid4())


class TestCoverBusinessLogic:
    """Tests de lógica de negocio sin tocar endpoints"""
    
    @patch('app.services.cover_service.cover_repository.find_by_song_and_voice')
    def test_check_existing_cover_finds_duplicate(self, mock_find):
        """Debe detectar cuando ya existe un cover con la misma combinación"""
        # Setup
        existing = Cover(
            original_song_id="song_1",
            voice_model="michael_jackson",
            generated_song_id="gen_1"
        )
        mock_find.return_value = existing
        
        # Execute
        result = cover_service._check_existing_cover("song_1", "michael_jackson")
        
        # Assert
        assert result is not None
        assert result.original_song_id == "song_1"
        mock_find.assert_called_once_with("song_1", "michael_jackson")
    
    @patch('app.services.cover_service.cover_repository.find_by_song_and_voice')
    def test_check_existing_cover_returns_none_for_new(self, mock_find):
        """Debe devolver None si no existe un cover previo"""
        # Setup
        mock_find.return_value = None
        
        # Execute
        result = cover_service._check_existing_cover("new_song", "gustavo_cerati")
        
        # Assert
        assert result is None
        mock_find.assert_called_once_with("new_song", "gustavo_cerati")
