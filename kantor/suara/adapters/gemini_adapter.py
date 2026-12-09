"""Adapter Gemini TTS via REST API v1beta (generateContent dengan responseModalities AUDIO)."""

import base64
import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

from .base import TTSAdapter, find_bin, load_dotenv_silently


class GeminiAdapter(TTSAdapter):
    """Menghasilkan audio menggunakan Gemini API TTS (butuh GEMINI_API_KEY di .env/lingkungan)."""

    name = "gemini"
    has_quota = True
    default_ext = ".wav"

    def __init__(
        self,
        model_id: str = "gemini-2.5-flash-preview-tts",
        voice_name: str = "Kore",
        style_prompt: str = "Bacakan dengan suara bahasa Indonesia yang santai, jelas, dan enerjik:",
    ):
        self.model_id = model_id
        self.voice_name = voice_name
        self.style_prompt = style_prompt

    def _resolve_api_key(self) -> str:
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not key:
            key = load_dotenv_silently().get("GEMINI_API_KEY", "").strip()
        if not key:
            raise RuntimeError("GEMINI_API_KEY tidak ditemukan di lingkungan maupun .env.")
        return key

    def _generate_to_file(self, text: str, tmp_path: Path) -> None:
        api_key = self._resolve_api_key()
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model_id}:generateContent"
        )
        prompt_text = f"{self.style_prompt} {text}".strip() if self.style_prompt else text
        payload = {
            "contents": [{"parts": [{"text": prompt_text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {
                        "prebuiltVoiceConfig": {"voiceName": self.voice_name}
                    }
                },
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Gemini TTS HTTP {exc.code}: {err_body[:300]}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Gemini TTS gagal jaringan: {exc.reason}") from exc

        try:
            b64_audio = body["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            pcm_bytes = base64.b64decode(b64_audio)
        except (KeyError, IndexError, ValueError) as exc:
            raise RuntimeError("Respons Gemini TTS tidak berisi data audio yang valid.") from exc

        pcm_tmp = tmp_path.with_suffix(".pcm")
        pcm_tmp.write_bytes(pcm_bytes)
        try:
            ffmpeg = find_bin("ffmpeg")
            conv = subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-f",
                    "s16le",
                    "-ar",
                    "24000",
                    "-ac",
                    "1",
                    "-i",
                    str(pcm_tmp),
                    str(tmp_path),
                    "-loglevel",
                    "error",
                ],
                capture_output=True,
                text=True,
            )
            if conv.returncode != 0:
                raise RuntimeError(f"Konversi PCM Gemini gagal: {conv.stderr.strip()}")
        finally:
            pcm_tmp.unlink(missing_ok=True)
