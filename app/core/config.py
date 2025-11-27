from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # Database
    COVER_DATABASE_USER: str = "postgres"
    COVER_DATABASE_PASSWORD: str = "postgres"
    COVER_DATABASE_HOST: str = "cover-db"
    COVER_DATABASE_PORT: str = "5432"
    COVER_DATABASE_NAME: str = "melodia_cover"
    
    # JWT/Seguridad
    AUTH_SECRET: str = "dev-secret"
    AUTH_ISSUER: str = "auth-service"
    AUTH_ALGORITHM: str = "HS256"
    
    # Service
    PORT: int = 8090
    SERVICE_NAME: str = "melodia-cover-service"
    
    # Traefik (API Gateway)
    ROUTER_URL: str = os.getenv("ROUTER_URL", "http://traefik:8080")
    
    # Auth Service (via Traefik)
    AUTH_SERVICE_USERNAME: str
    AUTH_SERVICE_PASSWORD: str
    
    # Catalog Service (via Traefik)
    CATALOG_ARTIST_ID: str
    
    # Cloudflare R2
    R2_ACCOUNT_ID: str
    R2_ACCESS_KEY_ID: str
    R2_SECRET_ACCESS_KEY: str
    R2_BUCKET: str = "melodia-covers"
    R2_ENDPOINT: str
    R2_PUBLIC_URL: str
    
    # Voice Models
    VOICE_MODELS_PATH: str = "/app/models"
    ENABLE_GPU: bool = False
    
    # Processing
    MAX_CONCURRENT_JOBS: int = 2
    TEMP_AUDIO_PATH: str = "/tmp/covers"
    
    # New Relic (optional)
    NEW_RELIC_LICENSE_KEY: Optional[str] = None
    
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+psycopg://{self.COVER_DATABASE_USER}:{self.COVER_DATABASE_PASSWORD}"
            f"@{self.COVER_DATABASE_HOST}:{self.COVER_DATABASE_PORT}/{self.COVER_DATABASE_NAME}"
        )

settings = Settings()
