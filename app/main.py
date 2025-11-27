import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.errors.middleware import Middleware
from app.core.database import init_db
from sqlalchemy.exc import ProgrammingError

@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        init_db()
    except ProgrammingError as e:
        if "DuplicatePreparedStatement" not in str(e):
            raise
    yield
    
app = FastAPI(
    title="Cover Service",
    description="API para gestionar portadas de canciones, álbumes y playlists.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(Middleware)
# Los routers se agregarán aquí cuando se implementen
# app.include_router(cover_router)
