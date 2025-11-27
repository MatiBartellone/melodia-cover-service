from sqlmodel import create_engine, Session, SQLModel
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, echo=True)

def get_session():
    with Session(engine) as session:
        yield session

def init_db():
    """
    Inicializa la base de datos creando todas las tablas definidas en los modelos.
    """
    # Importar todos los modelos para que SQLModel los registre
    from app.models.cover_model import Cover
    from app.models.voice_model import VoiceModel
    
    # Crear todas las tablas
    SQLModel.metadata.create_all(engine)
    
    # Inicializar voces disponibles si no existen
    _init_voice_models()

def _init_voice_models():
    """
    Inicializa los modelos de voz disponibles en la base de datos.
    """
    from app.models.voice_model import VoiceModel
    
    with Session(engine) as session:
        # Verificar si ya existen voces
        existing = session.query(VoiceModel).first()
        if existing:
            return
        
        # Crear voces iniciales
        voices = [
            VoiceModel(
                id="peppa_pig",
                name="Peppa Pig (Español Latino)",
                model_path=f"{settings.VOICE_MODELS_PATH}/peppa_pig.pth",
                language="es_LA",
                enabled=True
            ),
            VoiceModel(
                id="freddy_mercury",
                name="Freddy Mercury",
                model_path=f"{settings.VOICE_MODELS_PATH}/freddy_mercury.pth",
                language="en",
                enabled=True
            ),
            VoiceModel(
                id="homero_simpson",
                name="Homero Simpson (Español Latino)",
                model_path=f"{settings.VOICE_MODELS_PATH}/homero_simpson.pth",
                language="es_LA",
                enabled=True
            )
        ]
        
        for voice in voices:
            session.add(voice)
        
        session.commit()
