from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from fastapi import status
import logging
import traceback
from app.errors.exceptions import (
    CoverServiceException,
    CoverNotFoundException,
    InvalidCoverDataException
)
from app.errors.error_responses import (
    not_found_response,
    bad_request_response,
    internal_error_response
)

logger = logging.getLogger(__name__)

class Middleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except CoverNotFoundException as e:
            logger.warning(f"Cover not found: {str(e)}")
            return not_found_response(str(e))
        except InvalidCoverDataException as e:
            logger.warning(f"Invalid cover data: {str(e)}")
            return bad_request_response(str(e))
        except CoverServiceException as e:
            logger.error(f"Cover service error: {str(e)}")
            return internal_error_response(str(e))
        except Exception as e:
            logger.error(f"Unhandled exception: {str(e)}")
            logger.error(traceback.format_exc())
            return internal_error_response("Ha ocurrido un error inesperado")
