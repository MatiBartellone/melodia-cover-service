"""
Tests básicos del servicio de covers.
Solo testean endpoints HTTP y schemas, sin importar servicios internos.
"""
import pytest
from unittest.mock import patch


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


class TestCreateCoverEndpoint:
    """Tests para el endpoint de creación de covers"""
    
    @patch('app.services.cover_service.cover_repository.find_by_song_and_voice')
    @patch('app.services.cover_service.cover_repository.create')
    def test_create_cover_with_valid_voice_model(self, mock_create, mock_find, client):
        """Debe aceptar un modelo de voz válido"""
        # Setup: simular que no existe
        mock_find.return_value = None
        
        response = client.post(
            "/api/v1/covers",
            json={
                "song_id": "test_song_123",
                "voice_model": "michael_jackson"
            }
        )
        
        # Debería aceptar la petición (201) o indicar pending (202)
        assert response.status_code in [201, 202]
        data = response.json()
        assert "cover_id" in data
        assert "is_new" in data
    
    def test_create_cover_rejects_invalid_voice_model(self, client):
        """Debe rechazar modelos de voz inválidos"""
        response = client.post(
            "/api/v1/covers",
            json={
                "song_id": "test_song",
                "voice_model": "invalid_model_xyz"
            }
        )
        
        # Debería fallar validación (422)
        assert response.status_code == 422


class TestSchemas:
    """Tests de schemas sin importar servicios"""
    
    def test_create_cover_request_schema(self):
        """Debe validar el schema de request correctamente"""
        from app.schemas.cover_schemas import CreateCoverRequest
        from app.core.voices import VoiceModelId
        
        # Valid request
        request = CreateCoverRequest(
            song_id="test_123",
            voice_model=VoiceModelId.MICHAEL_JACKSON
        )
        assert request.song_id == "test_123"
        assert request.voice_model == "michael_jackson"
    
    def test_create_cover_response_schema(self):
        """Debe validar el schema de response correctamente"""
        from app.schemas.cover_schemas import CreateCoverResponse
        
        # Existing cover response
        response = CreateCoverResponse(
            cover_id="gen_123",
            generated_song_id="gen_123",
            message="Cover ya existe",
            is_new=False
        )
        assert response.is_new == False
        assert response.cover_id == "gen_123"
        
        # New cover response
        response_new = CreateCoverResponse(
            cover_id="pending",
            generated_song_id="pending",
            message="Processing",
            is_new=True
        )
        assert response_new.is_new == True
        assert response_new.cover_id == "pending"
