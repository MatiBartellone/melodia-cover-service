from enum import Enum
from typing import TypedDict

class VoiceModelId(str, Enum):
    PEPPA_PIG = "peppa_pig"
    FREDDY_MERCURY = "freddy_mercury"
    HOMERO_SIMPSON = "homero_simpson"

class VoiceModelInfo(TypedDict):
    id: str
    name: str
    model_path: str
    language: str
    description: str
    collection_id: str

VOICE_MODELS: dict[str, VoiceModelInfo] = {
    "peppa_pig": {
        "id": "peppa_pig",
        "name": "Peppa Pig",
        "model_path": "/app/models/peppa_pig.pth",
        "language": "español_LA",
        "description": "Voz de Peppa Pig en español latino",
        "collection_id": "692896b68888c47152e1ee29"
    },
    "freddy_mercury": {
        "id": "freddy_mercury",
        "name": "Freddy Mercury",
        "model_path": "/app/models/freddy_mercury.pth",
        "language": "english",
        "description": "Voz del legendario cantante de Queen",
        "collection_id": "692896258888c47152e1ee27"
    },
    "homero_simpson": {
        "id": "homero_simpson",
        "name": "Homero Simpson",
        "model_path": "/app/models/homero_simpson.pth",
        "language": "español_LA",
        "description": "Voz de Homero Simpson en español latino",
        "collection_id": "692896948888c47152e1ee28"
    }
}

def get_voice_model(voice_id: str) -> VoiceModelInfo | None:
    return VOICE_MODELS.get(voice_id)

def list_voice_models() -> list[VoiceModelInfo]:
    return list(VOICE_MODELS.values())

def is_valid_voice(voice_id: str) -> bool:
    return voice_id in VOICE_MODELS
