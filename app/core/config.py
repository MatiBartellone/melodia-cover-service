from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    port: int = 8090
    service_name: str = "melodia-cover-service"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
