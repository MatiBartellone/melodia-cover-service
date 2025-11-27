from fastapi import status
from fastapi.responses import JSONResponse

def create_error_response(status_code: int, message: str, detail: str = None):
    """
    Crea una respuesta de error estandarizada.
    """
    content = {
        "error": message,
        "status_code": status_code
    }
    if detail:
        content["detail"] = detail
    
    return JSONResponse(
        status_code=status_code,
        content=content
    )

def not_found_response(message: str = "Recurso no encontrado"):
    return create_error_response(status.HTTP_404_NOT_FOUND, message)

def bad_request_response(message: str = "Solicitud inválida", detail: str = None):
    return create_error_response(status.HTTP_400_BAD_REQUEST, message, detail)

def unauthorized_response(message: str = "No autorizado"):
    return create_error_response(status.HTTP_401_UNAUTHORIZED, message)

def internal_error_response(message: str = "Error interno del servidor"):
    return create_error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, message)
