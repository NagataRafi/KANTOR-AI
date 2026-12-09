"""Adapter mesin TTS untuk Kantor Konten AI."""

from .base import TTSAdapter, load_dotenv_silently, probe_duration
from .elevenlabs_adapter import ElevenLabsAdapter
from .gemini_adapter import GeminiAdapter
from .piper_adapter import PiperAdapter

ADAPTER_REGISTRY: dict[str, type[TTSAdapter]] = {
    "piper": PiperAdapter,
    "gemini": GeminiAdapter,
    "elevenlabs": ElevenLabsAdapter,
}

__all__ = [
    "ADAPTER_REGISTRY",
    "ElevenLabsAdapter",
    "GeminiAdapter",
    "PiperAdapter",
    "TTSAdapter",
    "load_dotenv_silently",
    "probe_duration",
]
