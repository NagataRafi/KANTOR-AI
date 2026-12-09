"""Komponen tipografi & sistem grafis UI dari referensi: header status, bounding box biru, subtitle, term emphasis, dan callout label."""

import math
from PIL import Image, ImageDraw
from .tema import (
    MARGIN_X,
    PALETTE,
    SAFE_Y_MAX,
    WIDTH,
    ease_out_back,
    ease_out_cubic,
    get_font,
    resolve_color,
)


def draw_bounding_box(
    draw: ImageDraw.ImageDraw,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    box_color: tuple[int, int, int] | None = None,
    alpha: int = 255,
):
    """Gambar kotak biru bergaya bounding box desain lengkap dengan 4 titik sudut putih."""
    col = box_color or PALETTE["biru_bbox"]
    draw.rectangle((x1, y1, x2, y2), fill=(*col, int(alpha * 0.92)), outline=(255, 255, 255, int(alpha * 0.65)), width=2)
    # 4 kotak titik sudut putih kecil seperti alat seleksi desain di referensi
    dot = 5
    corners = [(x1, y1), (x2, y1), (x1, y2), (x2, y2)]
    for cx, cy in corners:
        draw.rectangle(
            (cx - dot, cy - dot, cx + dot, cy + dot),
            fill=(255, 255, 255, alpha),
            outline=(*PALETTE["biru_bbox"], alpha),
            width=1,
        )


def _draw_text_with_keyword_bbox(
    draw: ImageDraw.ImageDraw,
    text: str,
    keyword: str | None,
    x: float,
    y: float,
    font,
    text_color: tuple[int, int, int],
    bbox_color: tuple[int, int, int],
    alpha: int = 255,
    shadow: bool = True,
):
    """Gambar satu baris teks dan sorot keyword (jika ada) dengan bounding box biru."""
    if not keyword:
        if shadow:
            draw.text((x, y + 4), text, font=font, fill=(*PALETTE["outline_gelap"], int(alpha * 0.85)))
        draw.text((x, y), text, font=font, fill=(*text_color, alpha))
        return

    low_text = text.lower()
    low_kw = keyword.lower().strip()
    idx = low_text.find(low_kw)
    if not low_kw or idx == -1:
        if shadow:
            draw.text((x, y + 4), text, font=font, fill=(*PALETTE["outline_gelap"], int(alpha * 0.85)))
        draw.text((x, y), text, font=font, fill=(*text_color, alpha))
        return

    before = text[:idx]
    match = text[idx : idx + len(low_kw)]
    after = text[idx + len(low_kw) :]

    # Ukur advance per segmen memakai textlength agar spasi akurat
    w_before = draw.textlength(before, font=font) if before else 0.0
    w_match = draw.textlength(match, font=font)
    bbox_full = draw.textbbox((0, 0), text, font=font)
    text_top = y + bbox_full[1]
    text_bot = y + bbox_full[3]

    # Tambah celah napas agar sudut putih bounding box tidak menabrak huruf/tanda baca di luar kotak
    gap_l = 8.0 if before else 0.0
    gap_r = 8.0 if after else 0.0
    pad_x = 10.0
    pad_y = 6.0

    match_x = x + w_before + gap_l
    bx1 = match_x - pad_x
    bx2 = match_x + w_match + pad_x
    by1 = text_top - pad_y
    by2 = text_bot + pad_y

    draw_bounding_box(draw, bx1, by1, bx2, by2, box_color=bbox_color, alpha=alpha)

    if shadow and before:
        draw.text((x, y + 4), before, font=font, fill=(*PALETTE["outline_gelap"], int(alpha * 0.85)))
    if before:
        draw.text((x, y), before, font=font, fill=(*text_color, alpha))

    draw.text((match_x, y), match, font=font, fill=(255, 255, 255, alpha))

    ax = match_x + w_match + gap_r
    if shadow and after:
        draw.text((ax, y + 4), after, font=font, fill=(*PALETTE["outline_gelap"], int(alpha * 0.85)))
    if after:
        draw.text((ax, y), after, font=font, fill=(*text_color, alpha))


def _fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int = 28, style: str = "bold"):
    sz = start_size
    while sz >= min_size:
        font = get_font(sz, style)
        if draw.textlength(text, font=font) <= max_width:
            return font
        sz -= 2
    return get_font(min_size, style)


def draw_header_status(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Header konsisten kiri atas (y >= 224): titik berwarna + kategori + judul pendek ber-bounding box."""
    kategori = str(params.get("kategori", "FAKTA")).upper()
    judul = str(params.get("judul", ""))
    kata_kunci = params.get("kata_kunci")
    dot_col = resolve_color(params.get("warna_titik"), PALETTE["biru_aliran"])

    enter = ease_out_cubic(local_t / 0.25)
    alpha = int(255 * enter)
    x = MARGIN_X
    y_cat = 230

    # Titik status berwarna
    r = 8
    draw.ellipse((x, y_cat + 8, x + 2 * r, y_cat + 8 + 2 * r), fill=(*dot_col, alpha))
    cat_font = get_font(25, "bold")
    draw.text((x + 26, y_cat + 1), kategori, font=cat_font, fill=(*PALETTE["redup"], alpha))

    # Judul pendek dengan bounding box pada kata kunci
    max_w = WIDTH - 2 * MARGIN_X - 16
    title_font = _fit_font(draw, judul, max_w, start_size=44, min_size=30, style="bold")
    y_title = 272 + (1.0 - enter) * 10.0
    _draw_text_with_keyword_bbox(
        draw,
        judul,
        kata_kunci,
        x,
        y_title,
        title_font,
        PALETTE["putih"],
        PALETTE["biru_bbox"],
        alpha=alpha,
        shadow=True,
    )


def draw_subtitle_highlight(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Subtitle tebal putih di area bawah zona aman (y ~ 1300-1490) dengan bounding box kata kunci."""
    baris_list = params.get("baris", [])
    if not baris_list:
        return
    default_y = int(params.get("y", 1320))
    # Pastikan subtitle selalu di dalam zona aman (y + estimasi tinggi <= SAFE_Y_MAX)
    base_y = min(default_y, SAFE_Y_MAX - 170)
    max_w = WIDTH - 2 * MARGIN_X - 24
    y_cursor = base_y

    for item in baris_list[:2]:
        teks = str(item.get("teks", ""))
        kata_kunci = item.get("kata_kunci")
        muncul = float(item.get("muncul_di_detik", 0.15))
        ukuran = item.get("ukuran", "besar")
        start_sz = 54 if ukuran == "besar" else (46 if ukuran == "sedang" else 38)

        font = _fit_font(draw, teks, max_w - 20, start_size=start_sz, min_size=30, style="bold")
        tw = draw.textlength(teks, font=font)
        # Kompensasi tambahan lebar jika ada bounding box di tengah baris
        extra_w = 0.0
        if kata_kunci:
            idx_kw = teks.lower().find(str(kata_kunci).lower().strip())
            if idx_kw != -1:
                if idx_kw > 0:
                    extra_w += 8.0
                if idx_kw + len(str(kata_kunci).strip()) < len(teks):
                    extra_w += 8.0
        bbox = draw.textbbox((0, 0), teks, font=font)
        th = bbox[3] - bbox[1]

        anim = ease_out_cubic((local_t - muncul) / 0.28)
        if anim > 0.0:
            alpha = int(255 * anim)
            tx = (WIDTH - (tw + extra_w)) / 2.0
            ty = y_cursor + (1.0 - anim) * 22.0
            _draw_text_with_keyword_bbox(
                draw,
                teks,
                kata_kunci,
                tx,
                ty,
                font,
                PALETTE["putih"],
                PALETTE["biru_bbox"],
                alpha=alpha,
                shadow=True,
            )
        y_cursor += th + 32


def draw_term_emphasis(
    frame: Image.Image,
    local_t: float,
    params: dict,
):
    """Teks penekanan istilah kuning tebal ber-outline gelap sedikit miring (pop-in)."""
    teks = str(params.get("teks", "")).upper()
    if not teks:
        return
    cx = int(params.get("x", WIDTH // 2))
    cy = int(params.get("y", 520))
    muncul = float(params.get("muncul_di_detik", 0.2))
    sudut = float(params.get("sudut_miring", -4.0))
    col = resolve_color(params.get("warna"), PALETTE["kuning"])
    base_sz = int(params.get("ukuran_font", 68))

    if local_t < muncul:
        return
    t_anim = (local_t - muncul) / 0.35
    scale = ease_out_back(t_anim) if t_anim < 1.0 else 1.0
    alpha = int(255 * min(1.0, t_anim * 1.8))

    font = get_font(base_sz, "bold")
    pad = 40
    dummy = Image.new("RGBA", (10, 10))
    dd = ImageDraw.Draw(dummy)
    bbox = dd.textbbox((0, 0), teks, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    cw = max(20, int(tw + pad * 2))
    ch = max(20, int(th + pad * 2))

    txt_img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt_img)
    tx = pad - bbox[0]
    ty = pad - bbox[1]
    # Outline gelap tebal
    for ox in (-4, -2, 0, 2, 4):
        for oy in (-4, -2, 0, 2, 4):
            if ox != 0 or oy != 0:
                td.text((tx + ox, ty + oy), teks, font=font, fill=(*PALETTE["outline_gelap"], alpha))
    td.text((tx, ty), teks, font=font, fill=(*col, alpha))

    if abs(sudut) > 0.1:
        txt_img = txt_img.rotate(sudut, resample=Image.Resampling.BICUBIC, expand=True)
    if abs(scale - 1.0) > 0.01:
        nw = max(4, int(txt_img.width * scale))
        nh = max(4, int(txt_img.height * scale))
        txt_img = txt_img.resize((nw, nh), Image.Resampling.BILINEAR)

    px = int(cx - txt_img.width / 2)
    py = int(cy - txt_img.height / 2)
    frame.paste(txt_img, (px, py), txt_img)


def draw_callout_label(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Kapsul putih bertepi bulat berlabel kapital gelap + garis putih ke titik target kuning."""
    teks = str(params.get("teks", "")).upper()
    if not teks:
        return
    x = float(params.get("x", 300))
    y = float(params.get("y", 520))
    target = params.get("target", [x, y + 120])
    tx, ty = float(target[0]), float(target[1])
    muncul = float(params.get("muncul_di_detik", 0.3))

    if local_t < muncul:
        return
    p_line = ease_out_cubic((local_t - muncul) / 0.25)
    p_pill = ease_out_cubic((local_t - muncul - 0.1) / 0.22)
    alpha_line = int(255 * p_line)
    alpha_pill = int(255 * p_pill)

    # Garis tipis dari target ke posisi kapsul
    cur_x = tx + (x - tx) * p_line
    cur_y = ty + (y - ty) * p_line
    draw.line((tx, ty, cur_x, cur_y), fill=(255, 255, 255, alpha_line), width=3)

    # Titik kuning di ujung target
    dot_r = 8
    draw.ellipse(
        (tx - dot_r, ty - dot_r, tx + dot_r, ty + dot_r),
        fill=(*PALETTE["kuning"], alpha_line),
        outline=(*PALETTE["outline_gelap"], alpha_line),
        width=2,
    )

    if p_pill > 0.02:
        font = get_font(24, "bold")
        bbox = draw.textbbox((0, 0), teks, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pad_x, pad_y = 20, 11
        pw = tw + pad_x * 2
        ph = th + pad_y * 2
        rx1 = x - pw / 2
        ry1 = y - ph / 2
        rx2 = x + pw / 2
        ry2 = y + ph / 2
        # Bayangan kapsul
        draw.rounded_rectangle((rx1 + 2, ry1 + 4, rx2 + 2, ry2 + 4), radius=int(ph / 2), fill=(8, 12, 22, int(alpha_pill * 0.55)))
        # Kapsul putih
        draw.rounded_rectangle(
            (rx1, ry1, rx2, ry2),
            radius=int(ph / 2),
            fill=(255, 255, 255, alpha_pill),
            outline=(*PALETTE["biru_bbox"], int(alpha_pill * 0.4)),
            width=2,
        )
        draw.text((x, y), teks, font=font, fill=(*PALETTE["hitam_teks"], alpha_pill), anchor="mm")
