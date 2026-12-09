"""Tema, palet warna referensi, fungsi easing, font terpasang, dan konstanta zona aman."""

import os
from PIL import ImageFont

WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Zona aman platform (TikTok, IG Reels, YT Shorts, FB Reels)
SAFE_TOP = 200
SAFE_BOTTOM = 380  # Batas y bawah aman = 1920 - 380 = 1540
SAFE_Y_MAX = HEIGHT - SAFE_BOTTOM
MARGIN_X = 80

# Palet warna resmi mengacu ke referensi_komponen_video_basement.md
PALETTE = {
    "latar_atas": (14, 21, 38),       # #0E1526
    "latar_bawah": (23, 35, 61),      # #17233D
    "tanah_gelap": (62, 46, 36),      # #3E2E24
    "tanah_terang": (92, 68, 52),     # #5C4434
    "beton": (148, 163, 184),         # #94A3B8
    "bata": (194, 84, 62),            # #C2543E
    "biru_bbox": (29, 122, 252),      # #1D7AFC (kotak bounding box sorotan)
    "biru_aliran": (56, 189, 248),    # #38BDF8 (air / udara / aliran)
    "kuning": (255, 212, 38),         # #FFD426 (istilah penting / panah gaya / titik callout)
    "merah": (255, 77, 90),           # #FF4D5A (masalah / mitos / bahaya)
    "hijau": (46, 213, 115),          # #2ED573 (solusi / stabil / selesai)
    "ungu": (167, 139, 250),          # #A78BFA (aksen tambahan)
    "oranye": (251, 146, 60),         # #FB923C (aksen energi / panas)
    "putih": (248, 250, 252),         # #F8FAFC
    "putih_murni": (255, 255, 255),   # #FFFFFF
    "redup": (148, 163, 184),         # #94A3B8
    "hitam_teks": (15, 23, 42),       # #0F172A
    "outline_gelap": (8, 12, 22),     # #080C16
}

COLOR_ALIASES = {
    "biru": PALETTE["biru_bbox"],
    "biru_bbox": PALETTE["biru_bbox"],
    "aliran": PALETTE["biru_aliran"],
    "biru_aliran": PALETTE["biru_aliran"],
    "cyan": PALETTE["biru_aliran"],
    "kuning": PALETTE["kuning"],
    "merah": PALETTE["merah"],
    "hijau": PALETTE["hijau"],
    "ungu": PALETTE["ungu"],
    "oranye": PALETTE["oranye"],
    "putih": PALETTE["putih"],
    "redup": PALETTE["redup"],
    "beton": PALETTE["beton"],
    "bata": PALETTE["bata"],
    "tanah": PALETTE["tanah_terang"],
    "hitam": PALETTE["hitam_teks"],
}


def resolve_color(value, default=(248, 250, 252)) -> tuple[int, int, int]:
    """Ubah nama warna alias atau kode hex #RRGGBB menjadi tuple RGB."""
    if value is None:
        return default
    if isinstance(value, (tuple, list)) and len(value) >= 3:
        return (int(value[0]), int(value[1]), int(value[2]))
    if isinstance(value, str):
        key = value.strip().lower()
        if key in COLOR_ALIASES:
            return COLOR_ALIASES[key]
        if key.startswith("#") and len(key) in (7, 9):
            return (int(key[1:3], 16), int(key[3:5], 16), int(key[5:7], 16))
    return default


def clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, val))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t: float) -> float:
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


_FONT_PATHS: dict[str, str] = {}
_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def find_font_path(style: str = "bold") -> str:
    """Cari font sans-serif yang terpasang di sistem Linux atau Windows."""
    if style in _FONT_PATHS:
        return _FONT_PATHS[style]
    candidates_map = {
        "bold": [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf",
            "/usr/share/fonts/truetype/ubuntu/Ubuntu[wdth,wght].ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\bahnschrift.ttf",
            r"C:\Windows\Fonts\verdanab.ttf",
        ],
        "regular": [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf",
            "/usr/share/fonts/truetype/ubuntu/Ubuntu[wdth,wght].ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\verdana.ttf",
        ],
        "heavy": [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/ubuntu/Ubuntu[wdth,wght].ttf",
            r"C:\Windows\Fonts\impact.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
        ],
    }
    for path in candidates_map.get(style, candidates_map["bold"]):
        if os.path.exists(path):
            _FONT_PATHS[style] = path
            return path
    raise FileNotFoundError(f"Font sistem untuk gaya '{style}' tidak ditemukan.")


def get_font(size: int, style: str = "bold") -> ImageFont.FreeTypeFont:
    path = find_font_path(style)
    key = (path, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, int(size))
    return _FONT_CACHE[key]
