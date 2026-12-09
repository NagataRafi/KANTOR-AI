"""Adapter Piper TTS (offline, tanpa kuota) memakai model id_ID-news_tts-medium."""

import subprocess
import sys
from pathlib import Path

from .base import REPO_ROOT, TTSAdapter, find_bin


class PiperAdapter(TTSAdapter):
    """Menghasilkan audio WAV secara offline memakai piper-tts di .venv."""

    name = "piper"
    has_quota = False
    default_ext = ".wav"

    def __init__(self, model_path: Path | None = None):
        self.model_path = model_path or (
            REPO_ROOT / "kantor" / "suara" / "models" / "id_ID-news_tts-medium.onnx"
        )
        venv_py = REPO_ROOT / ".venv" / "bin" / "python"
        self.python_bin = str(venv_py) if venv_py.exists() else sys.executable

    def _generate_to_file(self, text: str, tmp_path: Path) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model Piper tidak ditemukan: {self.model_path}")

        raw_wav = tmp_path if tmp_path.suffix.lower() == ".wav" else tmp_path.with_suffix(".piper.wav")
        res = subprocess.run(
            [self.python_bin, "-m", "piper", "-m", str(self.model_path), "-f", str(raw_wav)],
            input=text,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0 or not raw_wav.exists() or raw_wav.stat().st_size == 0:
            raise RuntimeError(f"Piper gagal (kode {res.returncode}): {res.stderr.strip()}")

        if raw_wav != tmp_path:
            ffmpeg = find_bin("ffmpeg")
            conv = subprocess.run(
                [ffmpeg, "-y", "-i", str(raw_wav), str(tmp_path), "-loglevel", "error"],
                capture_output=True,
                text=True,
            )
            raw_wav.unlink(missing_ok=True)
            if conv.returncode != 0:
                raise RuntimeError(f"Konversi ffmpeg Piper gagal: {conv.stderr.strip()}")
