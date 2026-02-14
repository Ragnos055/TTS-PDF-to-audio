"""Configuration centralisée du projet."""

import os
from pathlib import Path

# Répertoires
PROJECT_ROOT = Path(__file__).parent
CACHE_DIR = PROJECT_ROOT / ".tts_cache"
TEMP_DIR = Path(os.environ.get("TEMP", "/tmp"))

# Paramètres TTS
DEFAULT_ENGINE = "edge"
DEFAULT_VOICE_EDGE = "fr-FR-HenriNeural"
DEFAULT_LANGUAGE_GTTS = "fr"

VOICE_DEFAULTS = {
    "vits": "fr_FR-upmc",
    "edge": DEFAULT_VOICE_EDGE,
    "openai": "nova",
    "elevenlabs": "Rachel",
}

# Extraction texte
CHUNK_MAX_CHARS = {
    "edge": 5000,
    "gtts": 2000,
    "openai": 4096,
    "elevenlabs": 5000,
}

# Audio
AUDIO_PAUSE_MS = 500
AUDIO_BITRATE = "192k"
AUDIO_FORMAT = "mp3"

# Cache
HASHES_FILENAME = "chunk_hashes.json"
