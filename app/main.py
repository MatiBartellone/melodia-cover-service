import os

import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.v1.cover_router import router as cover_router
from app.errors.middleware import Middleware
from app.core.database import init_db
from sqlalchemy.exc import ProgrammingError

# Configure logging to show BackgroundTasks output
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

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
    description="API para gestionar creacion de covers de canciones.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(Middleware)

# Registrar router de covers
app.include_router(cover_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
