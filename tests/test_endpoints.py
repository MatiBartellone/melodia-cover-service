"""
Tests de endpoints HTTP básicos.
Solo smoke tests para verificar que la API responde correctamente.
"""


class TestHealthAndBasicEndpoints:
    """Tests básicos de salud de la API"""
    
    def test_voices_endpoint_is_accessible(self, client):
        """El endpoint de voces debe ser accesible"""
        response = client.get("/api/v1/voices")
        assert response.status_code == 200
    
    def test_voices_endpoint_returns_json(self, client):
        """El endpoint de voces debe devolver JSON válido"""
        response = client.get("/api/v1/voices")
        assert response.headers["content-type"] == "application/json"
        data = response.json()
        assert isinstance(data, list)
    
    def test_invalid_voice_model_is_rejected(self, client):
        """Debe rechazar modelos de voz inválidos"""
        response = client.post(
            "/api/v1/covers",
            json={
                "song_id": "test_song",
                "voice_model": "invalid_model_xyz"
            }
        )
        # Debería fallar validación (422) o lógica de negocio (400)
        assert response.status_code in [400, 422]
