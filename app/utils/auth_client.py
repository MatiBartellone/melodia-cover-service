"""
Cliente HTTP para el servicio de autenticación (via Traefik).
"""
import httpx
import logging
from typing import Optional
from datetime import datetime, timedelta
from app.core.config import settings

logger = logging.getLogger(__name__)

class AuthClient:
    """Cliente para interactuar con el servicio de autenticación"""
    
    def __init__(self):
        self.base_url = settings.traefik_url
        self.username = settings.auth_service_username
        self.password = settings.auth_service_password
        self._token: Optional[str] = None
        self._token_expiry: Optional[datetime] = None
    
    async def get_token(self) -> str:
        """
        Obtiene un token JWT del servicio de autenticación.
        Cachea el token mientras sea válido.
        
        Returns:
            str: Token JWT
        """
        # Si tenemos un token válido, retornarlo
        if self._token and self._token_expiry and datetime.utcnow() < self._token_expiry:
            return self._token
        
        # Obtener nuevo token
        await self._login()
        return self._token
    
    async def _login(self):
        """
        Realiza login en el servicio de autenticación.
        """
        url = f"{self.base_url}/auth/login"
        payload = {
            "email": self.username,
            "password": self.password
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                
                data = response.json()
                self._token = data.get("token") or data.get("access_token")
                
                if not self._token:
                    raise ValueError("No token found in auth response")
                
                # Asumir que el token expira en 1 hora (ajustar según sea necesario)
                self._token_expiry = datetime.utcnow() + timedelta(hours=1)
                
                logger.info("Successfully authenticated with auth service")
                
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error during login: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Failed to authenticate: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            raise Exception(f"Failed to authenticate: {str(e)}")
    
    def clear_token(self):
        """Limpia el token cacheado (útil si el token es inválido)"""
        self._token = None
        self._token_expiry = None


# Instancia global del cliente
auth_client = AuthClient()
