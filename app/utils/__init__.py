"""
Utilidades y clientes HTTP para servicios externos.
"""
from app.utils.auth_client import auth_client, AuthClient
from app.utils.playback_client import playback_client, PlaybackClient
from app.utils.catalog_client import catalog_client, CatalogClient

__all__ = [
    "auth_client",
    "AuthClient",
    "playback_client",
    "PlaybackClient",
    "catalog_client",
    "CatalogClient"
]
