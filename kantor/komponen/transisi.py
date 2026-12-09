"""Komponen transisi antar-scene yang halus dan konsisten."""

from PIL import Image
from .tema import clamp, ease_out_cubic


def apply_transition(
    frame: Image.Image,
    local_t: float,
    dur: float,
    transisi_masuk: str = "potong_cepat",
    transisi_keluar: str = "potong_cepat",
    durasi_transisi: float = 0.18,
) -> Image.Image:
    """Terapkan efek transisi masuk/keluar ringan (fade_hitam, geser_kiri, zoom_halus, potong_cepat)."""
    w, h = frame.size

    # Transisi masuk
    if transisi_masuk != "potong_cepat" and local_t < durasi_transisi:
        p = ease_out_cubic(clamp(local_t / durasi_transisi))
        if transisi_masuk == "fade_hitam":
            black = Image.new("RGB", (w, h), (10, 14, 26))
            frame = Image.blend(black, frame, p)
        elif transisi_masuk == "geser_kiri":
            shift = int((1.0 - p) * 140)
            canvas = Image.new("RGB", (w, h), (14, 21, 38))
            canvas.paste(frame, (shift, 0))
            frame = canvas
        elif transisi_masuk == "zoom_halus":
            scale = 1.0 + (1.0 - p) * 0.05
            nw, nh = int(w * scale), int(h * scale)
            zoomed = frame.resize((nw, nh), Image.Resampling.BILINEAR)
            cx = (nw - w) // 2
            cy = (nh - h) // 2
            frame = zoomed.crop((cx, cy, cx + w, cy + h))

    # Transisi keluar
    sisa = dur - local_t
    if transisi_keluar == "fade_hitam" and sisa < durasi_transisi:
        p = ease_out_cubic(clamp(sisa / durasi_transisi))
        black = Image.new("RGB", (w, h), (10, 14, 26))
        frame = Image.blend(black, frame, p)

    return frame
