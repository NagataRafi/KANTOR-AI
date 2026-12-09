"""Komponen objek stylized/cutaway, diagram fisika, perbandingan, cairan, partikel, retakan, dan indikator waktu."""

import math
from PIL import ImageDraw
from .tema import (
    PALETTE,
    ease_out_back,
    ease_out_cubic,
    get_font,
    lerp,
    resolve_color,
)


def _draw_iso_cube(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    size: float,
    angle: float,
    color_main: tuple[int, int, int],
    alpha: int = 255,
):
    s = size * 0.5
    verts = [
        (-s, -s, -s),
        (s, -s, -s),
        (s, s, -s),
        (-s, s, -s),
        (-s, -s, s),
        (s, -s, s),
        (s, s, s),
        (-s, s, s),
    ]
    cos_y, sin_y = math.cos(angle), math.sin(angle)
    tilt_x = 0.52
    cos_x, sin_x = math.cos(tilt_x), math.sin(tilt_x)

    proj = []
    for x, y, z in verts:
        x1 = x * cos_y + z * sin_y
        z1 = -x * sin_y + z * cos_y
        y2 = y * cos_x - z1 * sin_x
        z2 = y * sin_x + z1 * cos_x
        proj.append((cx + x1, cy + y2, z2))

    faces = [
        ([0, 1, 2, 3], 0.70),
        ([4, 5, 6, 7], 0.96),
        ([0, 1, 5, 4], 1.14),
        ([2, 3, 7, 6], 0.54),
        ([1, 2, 6, 5], 0.84),
        ([0, 3, 7, 4], 0.64),
    ]
    ordered = sorted(faces, key=lambda f: sum(proj[i][2] for i in f[0]) / 4.0)
    for idxs, shade in ordered:
        pts = [(proj[i][0], proj[i][1]) for i in idxs]
        fc = (
            min(255, max(0, int(color_main[0] * shade))),
            min(255, max(0, int(color_main[1] * shade))),
            min(255, max(0, int(color_main[2] * shade))),
            alpha,
        )
        draw.polygon(pts, fill=fc, outline=(248, 250, 252, min(alpha, 210)), width=3)


def draw_cross_section_box(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Wadah/struktur potongan melintang 2.5D orthographic (dinding, ruang dalam, atau lapisan bertingkat)."""
    x = float(params.get("x", 160))
    y = float(params.get("y", 460))
    w = float(params.get("w", 760))
    h = float(params.get("h", 640))
    gaya = params.get("gaya", "wadah")
    muncul = float(params.get("muncul_di_detik", 0.0))
    if local_t < muncul:
        return
    anim = ease_out_cubic((local_t - muncul) / 0.35)
    alpha = int(255 * anim)
    radius = int(params.get("radius", 24))
    wall = int(params.get("ketebalan_dinding", 18))
    warna_dinding = resolve_color(params.get("warna_dinding"), PALETTE["beton"])
    warna_isi = resolve_color(params.get("warna_isi"), (22, 32, 58))
    judul = params.get("judul")

    if gaya == "panel":
        draw.rounded_rectangle(
            (x, y, x + w, y + h),
            radius=radius,
            fill=(*warna_isi, int(alpha * 0.72)),
            outline=(*warna_dinding, int(alpha * 0.55)),
            width=3,
        )
    elif gaya == "wadah":
        # Wadah potongan melintang berbentuk U atau ruang tertutup dengan dinding tebal
        terbuka_atas = bool(params.get("terbuka_atas", False))
        draw.rounded_rectangle(
            (x, y, x + w, y + h),
            radius=radius,
            fill=(*warna_isi, int(alpha * 0.88)),
            outline=(*warna_dinding, alpha),
            width=wall,
        )
        if terbuka_atas:
            draw.rectangle((x + wall, y - 2, x + w - wall, y + wall + 4), fill=(14, 21, 38, alpha))
    elif gaya == "lapisan":
        # Lapisan bertumpuk horizontal (misal kerak/mantel/tanah/kulit/lapisan atmosfer)
        lapisan = params.get("lapisan", [])
        draw.rounded_rectangle(
            (x, y, x + w, y + h),
            radius=radius,
            fill=(*warna_isi, int(alpha * 0.8)),
            outline=(*warna_dinding, alpha),
            width=4,
        )
        cur_y = y + 6
        total_pct = sum(float(l.get("porsi", 1)) for l in lapisan) or 1.0
        inner_h = h - 12
        for idx, lap in enumerate(lapisan):
            lh = inner_h * (float(lap.get("porsi", 1)) / total_pct)
            lcol = resolve_color(lap.get("warna"), PALETTE["biru_aliran"])
            delay = muncul + idx * 0.12
            la = ease_out_cubic((local_t - delay) / 0.3)
            if la > 0:
                draw.rectangle(
                    (x + 8, cur_y, x + w - 8, cur_y + lh - 4),
                    fill=(*lcol, int(215 * la)),
                )
                if lap.get("label"):
                    f = get_font(26, "bold")
                    draw.text((x + w / 2, cur_y + lh / 2), str(lap["label"]), font=f, fill=(255, 255, 255, int(245 * la)), anchor="mm")
            cur_y += lh
    else:
        # Blok padat (seperti dinding beton / batu / blok uji)
        draw.rounded_rectangle(
            (x, y, x + w, y + h),
            radius=radius,
            fill=(*warna_dinding, int(alpha * 0.92)),
            outline=(255, 255, 255, int(alpha * 0.45)),
            width=3,
        )

    if judul:
        jf = get_font(30, "bold")
        draw.text((x + w / 2, y - 28), str(judul), font=jf, fill=(*PALETTE["putih"], alpha), anchor="mm")


def draw_blok_geometri(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Bentuk geometris bersih stylized dengan pilihan animasi halus."""
    bentuk = params.get("bentuk", "lingkaran")
    cx = float(params.get("x", 540))
    cy = float(params.get("y", 780))
    ukuran = float(params.get("ukuran", 120))
    warna = resolve_color(params.get("warna"), PALETTE["biru_aliran"])
    animasi = params.get("animasi", "diam")
    muncul = float(params.get("muncul_di_detik", 0.0))
    label = params.get("label")

    if local_t < muncul:
        return
    t_rel = local_t - muncul
    enter = ease_out_back(t_rel / 0.35) if t_rel < 0.35 else 1.0
    alpha = int(255 * min(1.0, t_rel / 0.25))

    dx, dy, scale, angle = 0.0, 0.0, enter, 0.5
    if animasi == "berputar":
        angle = 0.5 + t_rel * 0.9
    elif animasi == "berdenyut":
        scale *= 1.0 + 0.06 * math.sin(t_rel * 4.5)
    elif animasi == "naik_turun":
        dy = math.sin(t_rel * 3.2) * float(params.get("amplitudo", 16))
    elif animasi == "menggelinding":
        jarak = float(params.get("jarak", 140))
        dx = math.sin(t_rel * 2.2) * jarak * 0.5
    elif animasi == "menekan":
        dy = abs(math.sin(t_rel * 2.8)) * float(params.get("amplitudo", 24))

    px, py = cx + dx, cy + dy
    sz = ukuran * scale
    half = sz * 0.5

    if bentuk == "kubus_iso":
        _draw_iso_cube(draw, px, py, sz, angle, warna, alpha=alpha)
    elif bentuk == "lingkaran":
        draw.ellipse((px - half, py - half, px + half, py + half), fill=(*warna, alpha), outline=(255, 255, 255, int(alpha * 0.85)), width=4)
    elif bentuk == "persegi":
        rad = int(params.get("radius", 14))
        draw.rounded_rectangle((px - half, py - half, px + half, py + half), radius=rad, fill=(*warna, alpha), outline=(255, 255, 255, int(alpha * 0.85)), width=4)
    elif bentuk == "kapsul":
        w_k = float(params.get("lebar", sz * 1.6)) * scale
        h_k = float(params.get("tinggi", sz * 0.7)) * scale
        draw.rounded_rectangle((px - w_k / 2, py - h_k / 2, px + w_k / 2, py + h_k / 2), radius=int(h_k / 2), fill=(*warna, alpha), outline=(255, 255, 255, int(alpha * 0.8)), width=3)
    elif bentuk == "silinder":
        w_s = sz
        h_s = float(params.get("tinggi", sz * 1.4)) * scale
        draw.rounded_rectangle((px - w_s / 2, py - h_s / 2, px + w_s / 2, py + h_s / 2), radius=int(w_s * 0.25), fill=(*warna, alpha), outline=(255, 255, 255, int(alpha * 0.8)), width=3)
    elif bentuk == "segitiga":
        pts = [(px, py - half), (px + half, py + half), (px - half, py + half)]
        draw.polygon(pts, fill=(*warna, alpha), outline=(255, 255, 255, int(alpha * 0.85)), width=4)
    elif bentuk == "cincin_potong":
        # Cincin bersegmen (misal penampang saluran/katup/organ)
        r = half
        draw.arc((px - r, py - r, px + r, py + r), start=-40, end=40, fill=(*PALETTE["biru_aliran"], alpha), width=16)
        draw.arc((px - r, py - r, px + r, py + r), start=140, end=220, fill=(*PALETTE["biru_aliran"], alpha), width=16)
        draw.arc((px - r, py - r, px + r, py + r), start=40, end=140, fill=(*PALETTE["merah"], alpha), width=26)
        draw.arc((px - r, py - r, px + r, py + r), start=220, end=320, fill=(*PALETTE["merah"], alpha), width=26)

    if label:
        lf = get_font(28, "bold")
        draw.text((px, py + half + 32), str(label), font=lf, fill=(*PALETTE["putih"], alpha), anchor="mm")


def draw_bar_perbandingan(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Diagram batang perbandingan nilai dengan animasi tumbuh ease-out."""
    x = float(params.get("x", 150))
    y = float(params.get("y", 490))
    w = float(params.get("w", 780))
    h = float(params.get("h", 560))
    items = params.get("items", [])
    if not items:
        return
    muncul = float(params.get("muncul_di_detik", 0.15))
    if local_t < muncul:
        return

    # Bingkai dasar ringan
    draw.rounded_rectangle((x, y, x + w, y + h), radius=24, fill=(18, 28, 52, 165), outline=(255, 255, 255, 35), width=2)
    max_val = max(float(it.get("nilai", 1)) for it in items) or 1.0
    n = len(items)
    pad_x = 65
    gap = 45
    avail_w = w - 2 * pad_x - gap * max(0, n - 1)
    bar_w = max(50.0, avail_w / max(1, n))
    base_y = y + h - 95
    max_bar_h = h - 185

    val_font = get_font(34, "bold")
    lbl_font = get_font(26, "bold")

    for i, it in enumerate(items):
        p_bar = ease_out_cubic((local_t - muncul - i * 0.15) / 0.55)
        val = float(it.get("nilai", 0))
        ratio = val / max_val
        bh = max(12.0, max_bar_h * ratio * p_bar)
        bx1 = x + pad_x + i * (bar_w + gap)
        bx2 = bx1 + bar_w
        by1 = base_y - bh
        col = resolve_color(it.get("warna"), PALETTE["biru_aliran"])
        alpha = int(255 * min(1.0, p_bar * 2.0))

        draw.rounded_rectangle((bx1, by1, bx2, base_y), radius=14, fill=(*col, alpha), outline=(255, 255, 255, int(alpha * 0.7)), width=2)
        teks_nilai = str(it.get("teks_nilai", val))
        draw.text(((bx1 + bx2) / 2, by1 - 28), teks_nilai, font=val_font, fill=(*col, alpha), anchor="mm")
        draw.text(((bx1 + bx2) / 2, base_y + 38), str(it.get("label", "")), font=lbl_font, fill=(*PALETTE["putih"], alpha), anchor="mm")


def draw_force_arrow(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Panah gaya fisika / aliran gaya diagram (kuning dorong, hijau tahan, biru aliran, merah bahaya)."""
    dari = params.get("dari", [300, 700])
    ke = params.get("ke", [500, 700])
    x1, y1 = float(dari[0]), float(dari[1])
    x2, y2 = float(ke[0]), float(ke[1])
    jenis = params.get("jenis", "dorong_kuning")
    muncul = float(params.get("muncul_di_detik", 0.2))
    label = params.get("label")

    color_map = {
        "dorong_kuning": PALETTE["kuning"],
        "tahan_hijau": PALETTE["hijau"],
        "aliran_biru": PALETTE["biru_aliran"],
        "bahaya_merah": PALETTE["merah"],
    }
    col = resolve_color(params.get("warna"), color_map.get(jenis, PALETTE["kuning"]))

    if local_t < muncul:
        return
    t_rel = local_t - muncul
    grow = ease_out_cubic(t_rel / 0.35)
    pulse = 1.0 + 0.08 * math.sin(t_rel * 5.0)
    alpha = int(255 * min(1.0, grow * 1.5))

    cur_x2 = lerp(x1, x2, grow)
    cur_y2 = lerp(y1, y2, grow)
    dx = cur_x2 - x1
    dy = cur_y2 - y1
    length = math.hypot(dx, dy)
    if length < 8:
        return

    ux, uy = dx / length, dy / length
    px, py = -uy, ux  # vektor tegak lurus
    head_len = min(30.0, length * 0.42) * pulse
    head_w = 18.0 * pulse
    shaft_end_x = cur_x2 - ux * head_len * 0.75
    shaft_end_y = cur_y2 - uy * head_len * 0.75

    # Outline gelap untuk keterbacaan di atas background apapun
    draw.line((x1, y1, shaft_end_x, shaft_end_y), fill=(*PALETTE["outline_gelap"], alpha), width=16)
    draw.line((x1, y1, shaft_end_x, shaft_end_y), fill=(*col, alpha), width=10)

    tip = (cur_x2, cur_y2)
    left = (cur_x2 - ux * head_len + px * head_w, cur_y2 - uy * head_len + py * head_w)
    right = (cur_x2 - ux * head_len - px * head_w, cur_y2 - uy * head_len - py * head_w)
    draw.polygon([tip, left, right], fill=(*col, alpha), outline=(*PALETTE["outline_gelap"], alpha), width=2)

    if label and grow > 0.7:
        lf = get_font(25, "bold")
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 28
        txt = str(label)
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            draw.text((mx + ox, my + oy), txt, font=lf, fill=(*PALETTE["outline_gelap"], alpha), anchor="mm")
        draw.text((mx, my), txt, font=lf, fill=(*col, alpha), anchor="mm")


def draw_lapisan_air(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Lapisan cairan/gelombang beranimasi dengan level naik/turun."""
    x = float(params.get("x", 180))
    y = float(params.get("y", 700))
    w = float(params.get("w", 720))
    h = float(params.get("h", 360))
    level_awal = float(params.get("level_awal", 0.25))
    level_akhir = float(params.get("level_akhir", 0.65))
    muncul = float(params.get("muncul_di_detik", 0.1))
    col = resolve_color(params.get("warna"), PALETTE["biru_aliran"])

    if local_t < muncul:
        return
    t_rel = local_t - muncul
    p = ease_out_cubic(t_rel / 1.4)
    level = lerp(level_awal, level_akhir, p)
    water_top = y + h * (1.0 - max(0.05, min(0.95, level)))

    pts = []
    steps = 28
    for i in range(steps + 1):
        wx = x + (w * i / steps)
        wy = water_top + math.sin(i * 0.6 + t_rel * 5.0) * 7.0
        pts.append((wx, wy))
    pts.append((x + w, y + h))
    pts.append((x, y + h))
    draw.polygon(pts, fill=(*col, 135))
    draw.line(pts[: steps + 1], fill=(224, 242, 254, 220), width=4)


def draw_partikel_aliran(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Partikel bergerak searah (hujan, aliran darah/udara, rembesan, gelembung)."""
    area = params.get("area", [160, 440, 920, 1080])
    x1, y1, x2, y2 = float(area[0]), float(area[1]), float(area[2]), float(area[3])
    arah = params.get("arah", "turun")
    jumlah = int(params.get("jumlah", 22))
    kecepatan = float(params.get("kecepatan", 180.0))
    col = resolve_color(params.get("warna"), PALETTE["biru_aliran"])
    bentuk = params.get("bentuk", "titik")
    muncul = float(params.get("muncul_di_detik", 0.0))

    if local_t < muncul:
        return
    t_rel = local_t - muncul
    w = max(10.0, x2 - x1)
    h = max(10.0, y2 - y1)

    for i in range(jumlah):
        seed = i * 37.9
        u = (math.sin(seed) * 0.5 + 0.5)
        v = (math.cos(seed * 1.7) * 0.5 + 0.5)

        if arah == "turun":
            px = x1 + u * w
            py = y1 + ((v * h + t_rel * kecepatan) % h)
        elif arah == "naik":
            px = x1 + u * w
            py = y2 - ((v * h + t_rel * kecepatan) % h)
        elif arah == "kanan":
            px = x1 + ((u * w + t_rel * kecepatan) % w)
            py = y1 + v * h
        elif arah == "kiri":
            px = x2 - ((u * w + t_rel * kecepatan) % w)
            py = y1 + v * h
        else:
            ang = seed + t_rel * (kecepatan / 80.0)
            rad = min(w, h) * 0.35
            px = (x1 + x2) / 2 + math.cos(ang) * rad
            py = (y1 + y2) / 2 + math.sin(ang) * rad

        if bentuk == "tetes":
            draw.line((px, py - 10, px, py + 8), fill=(*col, 210), width=4)
        else:
            r = 5 + (i % 4)
            draw.ellipse((px - r, py - r, px + r, py + r), fill=(*col, 215))


def draw_retakan_overlay(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Garis retak zig-zag bertahap untuk adegan kerusakan/tekanan berlebih."""
    cx = float(params.get("x", 540))
    cy = float(params.get("y", 760))
    skala = float(params.get("skala", 1.0))
    col = resolve_color(params.get("warna"), PALETTE["merah"])
    muncul = float(params.get("muncul_di_detik", 0.3))
    if local_t < muncul:
        return
    p = ease_out_cubic((local_t - muncul) / 0.45)

    branches = [
        [(0, -90), (-24, -40), (16, 10), (-18, 65), (8, 110)],
        [(-24, -40), (-75, -15), (-110, 20)],
        [(16, 10), (70, 28), (105, -10)],
    ]
    for br in branches:
        segs = len(br) - 1
        max_seg = p * segs
        for s_idx in range(segs):
            if max_seg <= s_idx:
                break
            seg_p = min(1.0, max_seg - s_idx)
            p1 = (cx + br[s_idx][0] * skala, cy + br[s_idx][1] * skala)
            p2 = (
                cx + lerp(br[s_idx][0], br[s_idx + 1][0], seg_p) * skala,
                cy + lerp(br[s_idx][1], br[s_idx + 1][1], seg_p) * skala,
            )
            draw.line((p1[0], p1[1], p2[0], p2[1]), fill=(*PALETTE["outline_gelap"], 220), width=9)
            draw.line((p1[0], p1[1], p2[0], p2[1]), fill=(*col, 245), width=5)


def draw_time_indicator(
    draw: ImageDraw.ImageDraw,
    local_t: float,
    params: dict,
):
    """Ikon waktu >> (fast-forward) atau << (rewind) dari referensi."""
    jenis = params.get("jenis", "ff")
    cx = float(params.get("x", 920))
    cy = float(params.get("y", 420))
    simbol = ">>" if jenis == "ff" else "<<"
    col = PALETTE["biru_aliran"] if jenis == "ff" else PALETTE["kuning"]
    blink = 0.55 + 0.45 * math.sin(local_t * 7.0)
    alpha = int(255 * blink)

    draw.rounded_rectangle((cx - 46, cy - 26, cx + 46, cy + 26), radius=14, fill=(15, 23, 42, int(alpha * 0.85)), outline=(*col, alpha), width=2)
    f = get_font(30, "bold")
    draw.text((cx, cy - 1), simbol, font=f, fill=(*col, alpha), anchor="mm")
