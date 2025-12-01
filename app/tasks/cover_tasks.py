import logging
import asyncio
from app.core.celery_app import celery_app
from app.services.cover_service import cover_service
from app.schemas.cover_schemas import CreateCoverRequest

logger = logging.getLogger(__name__)

@celery_app.task(name="process_cover_task")
def process_cover_task(request_data: dict):
    """
    Celery task wrapper for the async cover processing logic.
    Since Celery is synchronous by default, we need to run the async service method in an event loop.
    """
    try:
        # Reconstruct the Pydantic model from the dict
        request = CreateCoverRequest(**request_data)
        
        logger.info(f"Worker received task for song {request.song_id}")
        
        # Run the async processing function
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
        loop.run_until_complete(cover_service._process_cover_task(request))
        
    except Exception as e:
        logger.error(f"Critical error in Celery task: {str(e)}")
        raise e
