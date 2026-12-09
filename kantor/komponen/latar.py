"""Komponen latar belakang studio/cross-section dan progress bar."""

import math
from PIL import Image, ImageDraw
from .tema import HEIGHT, MARGIN_X, PALETTE, WIDTH, clamp, lerp, resolve_color


def create_gradient_image(
    width: int,
    height: int,
    color_top: tuple[int, int, int],
    color_bottom: tuple[int, int, int],
) -> Image.Image:
    """Bangun citra gradien vertikal RGB secara cepat."""
    strip = Image.new("RGB", (1, height))
    px = strip.load()
    for y in range(height):
        t = y / max(1, height - 1)
        px[0, y] = (
            int(lerp(color_top[0], color_bottom[0], t)),
            int(lerp(color_top[1], color_bottom[1], t)),
            int(lerp(color_top[2], color_bottom[2], t)),
        )
    return strip.resize((width, height), Image.Resampling.BILINEAR)


def draw_backdrop_studio(
    frame: Image.Image,
    draw: ImageDraw.ImageDraw,
    global_t: float,
    params: dict | None = None,
):
    """Gambar elemen latar studio/cross-section: grid teknis, partikel, dan permukaan potongan."""
    p = params or {}
    mode = p.get("mode", "studio")
    show_grid = bool(p.get("grid", True))
    show_particles = bool(p.get("partikel", True))
    aksen = resolve_color(p.get("warna_aksen"), PALETTE["biru_aliran"])

    # Grid blueprint halus hanya pada zona panggung tengah-latar
    if show_grid:
        step = 90
        grid_col = (255, 255, 255, 13)
        for gx in range(0, WIDTH + 1, step):
            draw.line((gx, 0, gx, HEIGHT), fill=grid_col, width=1)
        for gy in range(0, HEIGHT + 1, step):
            draw.line((0, gy, WIDTH, gy), fill=grid_col, width=1)

    # Mode cross_section: lapisan tanah/permukaan cutaway di bagian bawah panggung
    if mode == "cross_section":
        horizon_y = int(p.get("garis_permukaan_y", 1180))
        soil_top = resolve_color(p.get("warna_lapisan_atas"), PALETTE["tanah_terang"])
        soil_deep = resolve_color(p.get("warna_lapisan_bawah"), PALETTE["tanah_gelap"])
        draw.rectangle((0, horizon_y, WIDTH, horizon_y + 18), fill=(*PALETTE["hijau"], 170))
        draw.rectangle((0, horizon_y + 18, WIDTH, horizon_y + 220), fill=(*soil_top, 165))
        draw.rectangle((0, horizon_y + 220, WIDTH, HEIGHT), fill=(*soil_deep, 185))
        # Titik-titik partikel putih pada lapisan tanah seperti referensi
        for i in range(42):
            px = int((math.sin(i * 41.7) * 0.5 + 0.5) * WIDTH)
            py = int(horizon_y + 35 + (math.cos(i * 19.3) * 0.5 + 0.5) * (HEIGHT - horizon_y - 50))
            pr = 2 + (i % 3)
            draw.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(255, 255, 255, 38))

    # Partikel titik melayang lembut agar layar tidak mati
    if show_particles:
        for i in range(24):
            seed = i * 57.31
            px = (math.sin(seed * 1.4) * 0.5 + 0.5) * WIDTH
            base_y = (math.cos(seed * 2.1) * 0.5 + 0.5) * HEIGHT
            py = (base_y - global_t * (16 + (i % 4) * 7)) % HEIGHT
            r = 2 + (i % 3)
            alpha = 26 + (i % 4) * 12
            col = aksen if i % 3 != 0 else PALETTE["kuning"]
            draw.ellipse((px - r, py - r, px + r, py + r), fill=(*col, alpha))


def draw_progress_bar(
    draw: ImageDraw.ImageDraw,
    global_t: float,
    total_dur: float,
    warna: str | None = None,
):
    """Progress bar tipis di batas atas zona aman (y = 204)."""
    col = resolve_color(warna, PALETTE["biru_aliran"])
    x1, x2, y = MARGIN_X, WIDTH - MARGIN_X, 204
    draw.rounded_rectangle((x1, y, x2, y + 7), radius=4, fill=(255, 255, 255, 42))
    ratio = clamp(global_t / max(0.01, total_dur))
    fill_x2 = x1 + int((x2 - x1) * ratio)
    if fill_x2 > x1 + 6:
        draw.rounded_rectangle((x1, y, fill_x2, y + 7), radius=4, fill=(*col, 240))
