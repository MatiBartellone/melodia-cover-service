from enum import Enum
from typing import TypedDict
from pathlib import Path

class VoiceModelId(str, Enum):
    PEPPA_PIG = "peppa_pig"
    FREDDY_MERCURY = "freddy_mercury"
    HOMERO_SIMPSON = "homero_simpson"
    MICHAEL_JACKSON = "michael_jackson"
    GUSTAVO_CERATI = "gustavo_cerati"

class ConversionParams(TypedDict):
    """Parámetros de conversión de voz RVC"""
    pitch_shift: int        # Cambio de tono en semitonos (-12 a +12)
    index_rate: float       # Tasa de uso del índice (0.0 a 1.0)
    filter_radius: int      # Radio de filtro mediano para pitch (0 a 7)
    rms_mix_rate: float     # Mezcla de volumen RMS (0.0 a 1.0)
    protect: float          # Protección de consonantes (0.0 a 0.5)

class VoiceModelInfo(TypedDict):
    id: str
    name: str
    model_path: str
    index_path: str
    language: str
    description: str
    collection_id: str
    rvc_version: str  # RVC version: 'v1' or 'v2'
    conversion_params: ConversionParams

# Base path for voice models
# Models are stored in app/voices_rvc/
MODELS_ROOT = Path(__file__).parent.parent / "voices_rvc"

VOICE_MODELS: dict[str, VoiceModelInfo] = {
    "peppa_pig": {
        "id": "peppa_pig",
        "name": "Peppa Pig",
        "model_path": str(MODELS_ROOT / "freddie_mercury" / "model.pth"),  # Usando modelo de Freddie para pruebas
        "index_path": str(MODELS_ROOT / "freddie_mercury" / "model.index"),
        "language": "español_LA",
        "description": "Alias de prueba (Usa modelo de Freddie Mercury)",
        "collection_id": "692896b68888c47152e1ee29",
        "rvc_version": "v2",
        "conversion_params": {
            "pitch_shift": 0,        # Voz muy aguda (infantil)
            "index_rate": 0.85,      # Alta fidelidad al modelo
            "filter_radius": 4,      # Suavizado alto para voz infantil
            "rms_mix_rate": 0.35,    # Más dinámica para expresividad
            "protect": 0.4           # Alta protección de consonantes
        }
    },
    "freddy_mercury": {
        "id": "freddy_mercury",
        "name": "Freddy Mercury",
        "model_path": str(MODELS_ROOT / "freddie_mercury" / "model.pth"),
        "index_path": str(MODELS_ROOT / "freddie_mercury" / "model.index"),
        "language": "english",
        "description": "Voz del legendario cantante de Queen",
        "collection_id": "692896258888c47152e1ee27",
        "rvc_version": "v2",
        "conversion_params": {
            "pitch_shift": 0,        # Mantener tono original
            "index_rate": 0.8,       # Alta fidelidad (voz muy característica)
            "filter_radius": 3,      # Balance para rock
            "rms_mix_rate": 0.3,     # Más dinámica para rock/opera
            "protect": 0.35          # Protección moderada-alta
        }
    },
    "homero_simpson": {
        "id": "homero_simpson",
        "name": "Homero Simpson",
        "model_path": str(MODELS_ROOT / "homero_simpson" / "model.pth"),
        "index_path": str(MODELS_ROOT / "homero_simpson" / "model.index"),
        "language": "español_LA",
        "description": "Voz de Homero Simpson en español latino",
        "collection_id": "692896948888c47152e1ee28",
        "rvc_version": "v2",
        "conversion_params": {
            "pitch_shift": -2,       # Ligeramente más grave
            "index_rate": 0.9,       # Muy alta fidelidad (voz muy distintiva)
            "filter_radius": 2,      # Menos suavizado para mantener carácter
            "rms_mix_rate": 0.25,    # Balance para voz cómica
            "protect": 0.3           # Protección moderada
        }
    },
    "michael_jackson": {
        "id": "michael_jackson",
        "name": "Michael Jackson",
        "model_path": str(MODELS_ROOT / "michael_jackson" / "model.pth"),
        "index_path": str(MODELS_ROOT / "michael_jackson" / "model.index"),
        "language": "english",
        "description": "Voz del Rey del Pop",
        "collection_id": "692f4859cca6222a07392d76",
        "rvc_version": "v2",
        "conversion_params": {
            "pitch_shift": 2,        # Voz más aguda característica
            "index_rate": 0.85,      # Alta fidelidad
            "filter_radius": 2,      # Poco suavizado para precisión
            "rms_mix_rate": 0.25,    # Balance para pop suave
            "protect": 0.4           # Alta protección (muchos "hee-hee", "shamone")
        }
    },
    "gustavo_cerati": {
        "id": "gustavo_cerati",
        "name": "Gustavo Cerati",
        "model_path": str(MODELS_ROOT / "gustavo_cerati" / "model.pth"),
        "index_path": str(MODELS_ROOT / "gustavo_cerati" / "model.index"),
        "language": "español_LA",
        "description": "Voz del legendario músico argentino",
        "collection_id": "692f4830cca6222a07392d75",
        "rvc_version": "v2",
        "conversion_params": {
            "pitch_shift": 0,        # Mantener tono original
            "index_rate": 0.75,      # Balance (voz versátil)
            "filter_radius": 3,      # Balance para rock argentino
            "rms_mix_rate": 0.28,    # Ligeramente más dinámica
            "protect": 0.33          # Protección balanceada
        }
    }
}

def get_voice_model(voice_id: str) -> VoiceModelInfo | None:
    return VOICE_MODELS.get(voice_id)

def list_voice_models() -> list[VoiceModelInfo]:
    return list(VOICE_MODELS.values())

def is_valid_voice(voice_id: str) -> bool:
    return voice_id in VOICE_MODELS
