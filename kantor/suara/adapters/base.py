"""Antarmuka dasar adapter TTS dan utilitas bersama (tanpa membocorkan kredensial)."""

import os
import shutil
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


def load_dotenv_silently(env_path: Path | None = None) -> dict[str, str]:
    """Muat pasangan KEY=VALUE dari .env ke dict tanpa mencetak isinya."""
    target = env_path or (REPO_ROOT / ".env")
    loaded: dict[str, str] = {}
    if not target.exists():
        return loaded
    for line in target.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        k, v = stripped.split("=", 1)
        key = k.strip()
        val = v.strip().strip('"').strip("'")
        if key and val:
            loaded[key] = val
    return loaded


def find_bin(name: str) -> str:
    """Cari binary di PATH atau ~/.local/bin."""
    found = shutil.which(name)
    if found:
        return found
    local_bin = Path.home() / ".local" / "bin" / name
    if local_bin.exists():
        return str(local_bin)
    raise FileNotFoundError(f"Executable '{name}' tidak ditemukan.")


def probe_duration(audio_path: Path) -> float:
    """Ukur durasi file audio (detik) menggunakan ffprobe."""
    ffprobe = find_bin("ffprobe")
    res = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


class TTSAdapter(ABC):
    """Antarmuka seragam: teks masuk -> satu file audio keluar (tulis sementara lalu rename)."""

    name: str = "base"
    has_quota: bool = False
    default_ext: str = ".wav"

    def synthesize(self, text: str, output_path: Path) -> Path:
        """Hasilkan audio ke file sementara lalu ganti nama ke output_path setelah sukses."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = output_path.with_name(f"{output_path.stem}.tmp{output_path.suffix}")
        if tmp_path.exists():
            tmp_path.unlink()
        try:
            self._generate_to_file(text, tmp_path)
            if not tmp_path.exists() or tmp_path.stat().st_size == 0:
                raise RuntimeError(f"Adapter {self.name} menghasilkan file kosong.")
            os.replace(tmp_path, output_path)
            return output_path
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink()
            raise

    @abstractmethod
    def _generate_to_file(self, text: str, tmp_path: Path) -> None:
        """Implementasi spesifik mesin untuk menulis audio ke tmp_path."""
