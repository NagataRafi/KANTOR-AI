"""Adapter ElevenLabs CLI (dipertahankan tanpa dihapus)."""

import os
import subprocess
from pathlib import Path

from .base import TTSAdapter, find_bin, load_dotenv_silently


class ElevenLabsAdapter(TTSAdapter):
    """Menghasilkan audio menggunakan ElevenLabs CLI (`elevenlabs text-to-speech convert`)."""

    name = "elevenlabs"
    has_quota = True
    default_ext = ".mp3"

    def __init__(
        self,
        voice_id: str = "TX3LPaxmHKxFdv7VOQHJ",
        model_id: str = "eleven_v4",
        output_format: str = "mp3_44100_128",
        stability: float = 0.5,
        similarity_boost: float = 0.75,
    ):
        self.voice_id = voice_id
        self.model_id = model_id
        self.output_format = output_format
        self.stability = stability
        self.similarity_boost = similarity_boost

    def _generate_to_file(self, text: str, tmp_path: Path) -> None:
        cli_bin = find_bin("elevenlabs")
        env = os.environ.copy()
        if "ELEVENLABS_API_KEY" not in env or not env["ELEVENLABS_API_KEY"].strip():
            dotenv_key = load_dotenv_silently().get("ELEVENLABS_API_KEY", "").strip()
            if dotenv_key:
                env["ELEVENLABS_API_KEY"] = dotenv_key

        cmd = [
            cli_bin,
            "text-to-speech",
            "convert",
            "--voice-id",
            self.voice_id,
            "--model-id",
            self.model_id,
            "--output-format",
            self.output_format,
            "--voice-settings.stability",
            str(self.stability),
            "--voice-settings.similarity-boost",
            str(self.similarity_boost),
            "--text",
            text,
            "--output",
            str(tmp_path),
        ]
        res = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if res.returncode != 0:
            err = (res.stderr or res.stdout or "").strip()
            raise RuntimeError(f"ElevenLabs gagal (kode {res.returncode}): {err[:300]}")
