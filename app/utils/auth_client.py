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
        self.base_url = settings.ROUTER_URL
        self.username = settings.AUTH_SERVICE_USERNAME
        self.password = settings.AUTH_SERVICE_PASSWORD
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
    
    async def _login(self, max_retries: int = 8):
        """
        Realiza login en el servicio de autenticación.
        Incluye reintentos automáticos para manejar cold starts de GCR.
        
        Args:
            max_retries: Número máximo de reintentos (default: 8)
        """
        import asyncio
        
        url = f"{self.base_url}/auth/admin/login"
        payload = {
            "username": "melodia",
            "password": "admin"
        }
        
        # Códigos de estado que indican cold start o problemas temporales
        retry_status_codes = {500, 502, 503, 504}
        
        last_exception = None
        last_status_code = None
        
        for attempt in range(1, max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    if attempt == 1:
                        logger.info("Attempting authentication with auth service")
                    else:
                        logger.info(f"Login retry attempt {attempt}/{max_retries}")
                    
                    response = await client.post(url, json=payload)
                    
                    # Si la respuesta es exitosa (2xx)
                    if response.is_success:
                        data = response.json()
                        self._token = data.get("access_token")
                        
                        if not self._token:
                            raise ValueError("No token found in auth response")
                        
                        # Asumir que el token expira en 10 horas
                        self._token_expiry = datetime.utcnow() + timedelta(hours=10)
                        
                        if attempt > 1:
                            logger.info(f"Successfully authenticated with auth service on attempt {attempt}")
                        else:
                            logger.info("Successfully authenticated with auth service")
                        return
                    
                    # Si es un error que amerita retry
                    if response.status_code in retry_status_codes:
                        last_status_code = response.status_code
                        logger.warning(
                            f"Received {response.status_code} (possibly cold start) during login, "
                            f"attempt {attempt}/{max_retries}"
                        )
                        
                        # Si no es el último intento, esperar con backoff exponencial
                        if attempt < max_retries:
                            # Backoff exponencial: 500ms, 1s, 2s, 4s, 8s, 16s, 32s
                            wait_time = min(0.5 * (2 ** (attempt - 1)), 32)
                            logger.info(f"Waiting {wait_time}s before retry...")
                            await asyncio.sleep(wait_time)
                            continue
                        else:
                            raise httpx.HTTPStatusError(
                                f"Failed after {max_retries} retries",
                                request=response.request,
                                response=response
                            )
                    else:
                        # Otros errores HTTP (4xx, etc.) no se reintentan
                        response.raise_for_status()
                        
            except httpx.HTTPStatusError as e:
                last_exception = e
                last_status_code = e.response.status_code if hasattr(e, 'response') and e.response else None
                
                # Si no es un código que amerita retry, lanzar inmediatamente
                if last_status_code and last_status_code not in retry_status_codes:
                    logger.error(f"HTTP error during login: {last_status_code}")
                    raise Exception(f"Failed to authenticate: {last_status_code}")
                
                # Si es el último intento, lanzar
                if attempt == max_retries:
                    logger.error(
                        f"HTTP error during login after {max_retries} retries: {last_status_code}"
                    )
                    raise Exception(f"Failed to authenticate after {max_retries} retries: {last_status_code}")
                
            except httpx.RequestError as e:
                last_exception = e
                logger.warning(f"Request error during login attempt {attempt}/{max_retries}: {str(e)}")
                
                # Si no es el último intento, esperar y reintentar
                if attempt < max_retries:
                    wait_time = min(0.5 * (2 ** (attempt - 1)), 32)
                    logger.info(f"Waiting {wait_time}s before retry...")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    logger.error(f"Request error during login after {max_retries} retries: {str(e)}")
                    raise Exception(f"Failed to authenticate after {max_retries} retries: {str(e)}")
            
            except Exception as e:
                last_exception = e
                logger.error(f"Unexpected error during login: {str(e)}")
                raise Exception(f"Failed to authenticate: {str(e)}")
        
        # No debería llegar aquí, pero por si acaso
        error_msg = f"Failed to authenticate after {max_retries} retries"
        if last_status_code:
            error_msg += f". Last status: {last_status_code}"
        if last_exception:
            error_msg += f". Last error: {str(last_exception)}"
        
        logger.error(error_msg)
        raise Exception(error_msg)
    
    def clear_token(self):
        """Limpia el token cacheado (útil si el token es inválido)"""
        self._token = None
        self._token_expiry = None


# Instancia global del cliente
auth_client = AuthClient()
