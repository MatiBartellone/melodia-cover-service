from sqlmodel import create_engine, Session
from app.core.config import settings

engine = create_engine(settings.database_url, echo=True)

def get_session():
    with Session(engine) as session:
        yield session

def init_db():
    # Aquí se inicializará la base de datos y se crearán las tablas
    pass
