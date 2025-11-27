from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    database_url: str
    
    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    
    # Service
    port: int = 8090
    service_name: str = "melodia-cover-service"
    
    # Traefik (API Gateway)
    traefik_url: str = "http://traefik:8080"
    
    # Auth Service (via Traefik)
    auth_service_username: str
    auth_service_password: str
    
    # Catalog Service (via Traefik)
    catalog_artist_id: str
    
    # Cloudflare R2
    r2_account_id: str
    r2_access_key_id: str
    r2_secret_access_key: str
    r2_bucket: str = "melodia-covers"
    r2_endpoint: str
    r2_public_url: str
    
    # Voice Models
    voice_models_path: str = "/app/models"
    enable_gpu: bool = False
    
    # Processing
    max_concurrent_jobs: int = 2
    temp_audio_path: str = "/tmp/covers"
    
    # New Relic (optional)
    new_relic_license_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
