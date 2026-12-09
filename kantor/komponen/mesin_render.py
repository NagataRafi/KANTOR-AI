"""Mesin komposisi frame dan render MP4 berbasis library komponen (Pillow + ffmpeg)."""

import json
import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

from .latar import create_gradient_image, draw_backdrop_studio, draw_progress_bar
from .objek import (
    draw_bar_perbandingan,
    draw_blok_geometri,
    draw_cross_section_box,
    draw_force_arrow,
    draw_lapisan_air,
    draw_partikel_aliran,
    draw_retakan_overlay,
    draw_time_indicator,
)
from .tema import FPS, HEIGHT, PALETTE, WIDTH, resolve_color
from .tipografi import (
    draw_callout_label,
    draw_header_status,
    draw_subtitle_highlight,
    draw_term_emphasis,
)
from .transisi import apply_transition

COMPONENT_REGISTRY = {
    "backdrop_studio": draw_backdrop_studio,
    "cross_section_box": draw_cross_section_box,
    "blok_geometri": draw_blok_geometri,
    "bar_perbandingan": draw_bar_perbandingan,
    "force_arrow": draw_force_arrow,
    "lapisan_air": draw_lapisan_air,
    "partikel_aliran": draw_partikel_aliran,
    "retakan_overlay": draw_retakan_overlay,
    "time_indicator": draw_time_indicator,
    "callout_label": draw_callout_label,
    "term_emphasis": draw_term_emphasis,
}


def find_executable(name: str) -> str:
    """Cari ffmpeg / ffprobe di PATH, D:\\KANTOR AI\\.tools\\ffmpeg, atau WinGet."""
    found = shutil.which(name)
    if found:
        return found
    search_roots = [
        Path(r"D:\KANTOR AI\.tools\ffmpeg"),
        Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Links",
        Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages",
    ]
    exe = f"{name}.exe"
    for root in search_roots:
        if root.exists():
            for match in root.rglob(exe):
                return str(match)
    raise FileNotFoundError(f"Executable {name} tidak ditemukan.")


def render_component_frame(
    bg: Image.Image,
    scene: dict,
    local_t: float,
    global_t: float,
    total_dur: float,
) -> Image.Image:
    """Susun satu frame video dari daftar komponen pada satu scene di 04_scenes.json."""
    dur = float(scene["durasi_detik"])
    frame = bg.copy()
    draw = ImageDraw.Draw(frame, "RGBA")

    # 1. Latar studio/cross-section
    latar_cfg = scene.get("latar", {"mode": "studio", "grid": True, "partikel": True})
    draw_backdrop_studio(frame, draw, global_t, latar_cfg)

    # 2. Progress bar & Header status konsisten
    draw_progress_bar(draw, global_t, total_dur)
    if "header" in scene:
        draw_header_status(draw, local_t, scene["header"])

    # 3. Komponen visual panggung sesuai urutan lapisan
    for comp in scene.get("komponen", []):
        ctype = comp.get("jenis")
        params = comp.get("parameter", {})
        if ctype == "term_emphasis":
            # term_emphasis butuh paste citra miring dengan alpha
            draw_term_emphasis(frame, local_t, params)
            draw = ImageDraw.Draw(frame, "RGBA")
        elif ctype == "backdrop_studio":
            draw_backdrop_studio(frame, draw, global_t, params)
        elif ctype in COMPONENT_REGISTRY:
            COMPONENT_REGISTRY[ctype](draw, local_t, params)
        else:
            raise ValueError(f"Komponen tidak dikenal di KATALOG: '{ctype}'")

    # 4. Subtitle dengan sorotan bounding box kata kunci
    if "subtitle" in scene:
        draw_subtitle_highlight(draw, local_t, scene["subtitle"])

    # 5. Transisi masuk / keluar
    t_in = scene.get("transisi_masuk", "potong_cepat")
    t_out = scene.get("transisi_keluar", "potong_cepat")
    frame = apply_transition(frame, local_t, dur, transisi_masuk=t_in, transisi_keluar=t_out)
    return frame


def load_spec(scenes_json: Path) -> tuple[dict, Image.Image]:
    with open(scenes_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    res = data.get("resolusi", [WIDTH, HEIGHT])
    pal = data.get("palet", {})
    c_top = resolve_color(pal.get("latar_atas"), PALETTE["latar_atas"])
    c_bot = resolve_color(pal.get("latar_bawah"), PALETTE["latar_bawah"])
    bg = create_gradient_image(int(res[0]), int(res[1]), c_top, c_bot)
    return data, bg


def generate_scene_previews(scenes_json: Path, previews_dir: Path) -> list[Path]:
    """Gambar 1 PNG pemeriksaan dari momen paling ramai tiap scene."""
    data, bg = load_spec(scenes_json)
    total_dur = sum(float(s["durasi_detik"]) for s in data["scenes"])
    previews_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    acc = 0.0
    for sc in data["scenes"]:
        dur = float(sc["durasi_detik"])
        sample_t = min(dur - 0.2, max(1.2, dur * 0.78))
        img = render_component_frame(bg, sc, sample_t, acc + sample_t, total_dur)
        out = previews_dir / f"preview_{sc['id']}.png"
        img.save(out)
        outputs.append(out)
        acc += dur
    return outputs


def render_single_scene(
    ffmpeg_bin: str,
    bg: Image.Image,
    scene: dict,
    start_global: float,
    total_dur: float,
    fps: int,
    scenes_dir: Path,
) -> Path:
    """Render satu scene ke .tmp.mp4 lalu ganti nama setelah ffmpeg exit 0."""
    scenes_dir.mkdir(parents=True, exist_ok=True)
    w, h = bg.size
    dur = float(scene["durasi_detik"])
    n_frames = int(round(dur * fps))
    tmp_path = scenes_dir / f"{scene['id']}.tmp.mp4"
    final_path = scenes_dir / f"{scene['id']}.mp4"

    cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}",
        "-r", str(fps),
        "-i", "pipe:0",
        "-c:v", "libx264",
        "-crf", "18",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        "-threads", "2",
        str(tmp_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for fidx in range(n_frames):
            local_t = fidx / fps
            img = render_component_frame(bg, scene, local_t, start_global + local_t, total_dur)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
    except (BrokenPipeError, OSError):
        pass
    stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg gagal pada scene '{scene['id']}' (kode {rc}):\n{stderr}")
    os.replace(tmp_path, final_path)
    return final_path


def concat_scenes(ffmpeg_bin: str, scenes: list[dict], scenes_dir: Path, output_mp4: Path):
    """Gabung seluruh scene MP4 dengan concat demuxer dan -c copy tanpa encode ulang."""
    concat_file = scenes_dir / "concat.txt"
    with open(concat_file, "w", encoding="utf-8") as f:
        for sc in scenes:
            p = (scenes_dir / f"{sc['id']}.mp4").resolve()
            f.write(f"file '{p.as_posix()}'\n")
    tmp_out = output_mp4.with_suffix(".tmp.mp4")
    cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(tmp_out),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Concat demuxer gagal:\n{res.stderr}")
    os.replace(tmp_out, output_mp4)


def probe_video(ffprobe_bin: str, video_path: Path) -> dict:
    cmd = [
        ffprobe_bin,
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,codec_name,pix_fmt",
        "-show_entries", "format=duration,size",
        "-of", "json",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def render_video_from_spec(scenes_json: Path, output_mp4: Path, render_log: Path, only_scene: str | None = None) -> dict:
    """Render penuh (atau hanya 1 scene jika only_scene diisi) dan tulis 05_render_log.md."""
    data, bg = load_spec(scenes_json)
    fps = int(data.get("fps", FPS))
    total_dur = sum(float(s["durasi_detik"]) for s in data["scenes"])
    scenes_dir = output_mp4.parent / "scenes"
    ffmpeg_bin = find_executable("ffmpeg")
    ffprobe_bin = find_executable("ffprobe")

    acc = 0.0
    for sc in data["scenes"]:
        if only_scene is None or only_scene == sc["id"]:
            render_single_scene(ffmpeg_bin, bg, sc, acc, total_dur, fps, scenes_dir)
        acc += float(sc["durasi_detik"])

    concat_scenes(ffmpeg_bin, data["scenes"], scenes_dir, output_mp4)
    info = probe_video(ffprobe_bin, output_mp4)
    stream = info["streams"][0]
    fmt = info["format"]
    dur = float(fmt["duration"])
    size_kb = int(fmt["size"]) / 1024.0

    log_txt = (
        "STATUS: SELESAI\n"
        "## Log Render\n"
        f"- File keluaran: `{output_mp4.name}`\n"
        f"- Codec: {stream['codec_name']} ({stream['pix_fmt']})\n"
        f"- Resolusi: {stream['width']}x{stream['height']}\n"
        f"- FPS: {stream['r_frame_rate']}\n"
        f"- Durasi aktual: {dur:.3f} detik (target: {total_dur:.1f} detik, selisih: {abs(dur - total_dur):.3f} detik)\n"
        f"- Ukuran file: {size_kb:.1f} KB\n"
        f"- Scene dirender ({len(data['scenes'])}): " + ", ".join(s["id"] for s in data["scenes"]) + "\n"
    )
    render_log.write_text(log_txt, encoding="utf-8")
    return info
