class CoverServiceException(Exception):
    """Excepción base para el servicio de covers"""
    pass

class CoverNotFoundException(CoverServiceException):
    """Excepción cuando no se encuentra una cover"""
    pass

class InvalidCoverDataException(CoverServiceException):
    """Excepción cuando los datos de la cover son inválidos"""
    pass
