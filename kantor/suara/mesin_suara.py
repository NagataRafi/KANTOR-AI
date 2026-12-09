"""Orkestrator multi-mesin TTS (Piper, Gemini, ElevenLabs) dan penggabungan audio-video."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from kantor.komponen.mesin_render import (  # noqa: E402
    concat_scenes,
    load_spec,
    probe_video,
    render_single_scene,
)
from kantor.komponen.tema import FPS  # noqa: E402
from kantor.suara.adapters import ADAPTER_REGISTRY, probe_duration  # noqa: E402
from kantor.suara.adapters.base import find_bin  # noqa: E402


def parse_suara_config(config_path: Path | None = None) -> dict[str, str]:
    """Baca field konfigurasi dari kantor/suara/suara_config.md."""
    path = config_path or (REPO_ROOT / "kantor" / "suara" / "suara_config.md")
    text = path.read_text(encoding="utf-8")
    cfg: dict[str, str] = {"mesin": "piper", "mesin_cadangan": "piper"}
    for line in text.splitlines():
        m = re.match(r"^\s*-\s+\*\*([^*:]+):?\*\*:?\s*`([^`]+)`", line)
        if m:
            key = m.group(1).strip().lower().replace(" ", "_")
            cfg[key] = m.group(2).strip()
    return cfg


def build_adapter(engine_name: str, cfg: dict[str, str]):
    """Inisialisasi adapter sesuai nama mesin."""
    key = engine_name.strip().lower()
    if key not in ADAPTER_REGISTRY:
        raise ValueError(f"Mesin TTS tidak dikenal: '{engine_name}'")
    cls = ADAPTER_REGISTRY[key]
    if key == "gemini":
        return cls(
            model_id=cfg.get("model", "gemini-2.5-flash-preview-tts"),
            voice_name=cfg.get("nama_suara_(prebuiltvoiceconfig)", "Kore"),
        )
    if key == "elevenlabs":
        return cls(
            voice_id=cfg.get("voice_id", "TX3LPaxmHKxFdv7VOQHJ"),
            model_id=cfg.get("model", "eleven_v4"),
            output_format=cfg.get("format_keluaran", "mp3_44100_128"),
        )
    return cls()


def synthesize_with_fallback(
    text: str,
    out_path: Path,
    primary_name: str,
    fallback_name: str,
    cfg: dict[str, str],
) -> tuple[str, Path, str]:
    """Jalankan mesin utama; jika gagal, otomatis beralih ke mesin cadangan."""
    primary = build_adapter(primary_name, cfg)
    try:
        out = primary.synthesize(text, out_path)
        return primary.name, out, "DIBUAT"
    except Exception as exc:
        if fallback_name == primary_name:
            raise
        fallback = build_adapter(fallback_name, cfg)
        fb_path = out_path.with_suffix(fallback.default_ext)
        out = fallback.synthesize(text, fb_path)
        return fallback.name, out, f"FALLBACK ({primary.name} gagal: {str(exc)[:120]})"


def run_mode_b(date_dir: Path, approved: bool = False, draft_note: str = "") -> Path:
    """Mode B: buat audio per scene, patuhi aturan kuota, dan tulis 08_audio_log.md."""
    cfg = parse_suara_config()
    primary_name = cfg.get("mesin", "piper").lower()
    fallback_name = cfg.get("mesin_cadangan", "piper").lower()
    primary_adapter = build_adapter(primary_name, cfg)

    scenes_data = json.loads((date_dir / "04_scenes.json").read_text(encoding="utf-8"))
    scenes = scenes_data["scenes"]
    total_chars = sum(len(s["narasi"].strip()) for s in scenes)

    if primary_adapter.has_quota and not approved:
        pending_log = [
            "STATUS: MENUNGGU PERSETUJUAN",
            "",
            f"# Log Pembuatan Audio - {date_dir.name}",
            "",
            f"- Mesin utama: `{primary_name}` (memiliki kuota) | Cadangan: `{fallback_name}`",
            f"- Total karakter yang akan dikirim: **{total_chars}**",
            "- Menunggu jawaban manusia: `buat audio`",
        ]
        log_path = date_dir / "08_audio_log.md"
        log_path.write_text("\n".join(pending_log) + "\n", encoding="utf-8")
        print(f"MENUNGGU PERSETUJUAN: {total_chars} karakter untuk mesin '{primary_name}'.")
        return log_path

    audio_dir = date_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    rows: list[str] = []
    engines_used: list[str] = []

    for idx, sc in enumerate(scenes, 1):
        sid = sc["id"]
        narasi = sc["narasi"].strip()
        sha = hashlib.sha256(narasi.encode("utf-8")).hexdigest()
        target_path = audio_dir / f"scene_{idx:02d}_{sid}{primary_adapter.default_ext}"
        used_engine, final_audio, status_txt = synthesize_with_fallback(
            narasi, target_path, primary_name, fallback_name, cfg
        )
        dur = probe_duration(final_audio)
        engines_used.append(used_engine)
        rows.append(
            f"| {idx} | {sid} | audio/{final_audio.name} | {used_engine} | {len(narasi)} | {dur:.3f} | `{sha}` | {status_txt} |"
        )

    note_line = f"- Catatan versi: {draft_note}\n" if draft_note else ""
    log_lines = [
        "STATUS: SELESAI",
        "",
        f"# Log Pembuatan Audio - {date_dir.name}",
        "",
        f"- Mesin utama: `{primary_name}` | Mesin cadangan: `{fallback_name}`",
        f"- Total karakter: {total_chars}",
        *( [note_line.strip()] if note_line else [] ),
        "",
        "| No | ID Scene | File Audio | Mesin Dipakai | Karakter | Durasi Audio (detik) | SHA256 | Status |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        *rows,
    ]
    log_path = date_dir / "08_audio_log.md"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    return log_path


def run_mode_c(date_dir: Path, draft_note: str = "") -> Path:
    """Mode C: hitung durasi final, render ulang scene berubah, normalkan -14 LUFS, mux ke 05_video_suara.mp4."""
    scenes_json = date_dir / "04_scenes.json"
    data, bg = load_spec(scenes_json)
    fps = int(data.get("fps", FPS))
    ffmpeg_bin = find_bin("ffmpeg")
    ffprobe_bin = find_bin("ffprobe")
    audio_dir = date_dir / "audio"
    scenes_dir = date_dir / "scenes"

    audio_files: list[Path] = []
    audio_durs: list[float] = []
    changed_ids: set[str] = set()
    dur_rows: list[str] = []

    for idx, sc in enumerate(data["scenes"], 1):
        sid = sc["id"]
        matches = sorted(audio_dir.glob(f"scene_{idx:02d}_{sid}.*"))
        if not matches:
            raise FileNotFoundError(f"Audio untuk scene '{sid}' tidak ditemukan di {audio_dir}")
        af = matches[0]
        adur = probe_duration(af)
        orig_dur = float(sc["durasi_detik"])
        new_dur = max(orig_dur, round(adur + 0.5, 1))
        changed = abs(new_dur - orig_dur) > 1e-6
        if changed:
            changed_ids.add(sid)
            sc["durasi_detik"] = new_dur
        audio_files.append(af)
        audio_durs.append(adur)
        dur_rows.append(
            f"| {sid} | {orig_dur:.1f} | {adur:.3f} | {new_dur:.1f} | {'Ya' if changed else 'Tidak'} |"
        )

    total_dur = sum(float(sc["durasi_detik"]) for sc in data["scenes"])
    final_spec_path = date_dir / "04_scenes_final.json"
    final_spec_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if total_dur > 30.0:
        raise RuntimeError(
            f"Total durasi ({total_dur:.1f}s) melebihi 30.0 detik; minta Agen Naskah mempersingkat."
        )

    video_no_audio = date_dir / "05_video.mp4"
    if changed_ids or not video_no_audio.exists():
        acc = 0.0
        for sc in data["scenes"]:
            sid = sc["id"]
            if sid in changed_ids or not (scenes_dir / f"{sid}.mp4").exists():
                render_single_scene(ffmpeg_bin, bg, sc, acc, total_dur, fps, scenes_dir)
            acc += float(sc["durasi_detik"])
        concat_scenes(ffmpeg_bin, data["scenes"], scenes_dir, video_no_audio)

    # Bangun filter_complex untuk offset 0.2s tiap scene + amix + loudnorm -14 LUFS
    cmd = [ffmpeg_bin, "-y"]
    for af in audio_files:
        cmd.extend(["-i", str(af)])

    filters = []
    mix_labels = []
    acc_ms = 0
    for idx, sc in enumerate(data["scenes"]):
        delay_ms = acc_ms + 200
        filters.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},apad=whole_dur={total_dur:.3f}[a{idx}]")
        mix_labels.append(f"[a{idx}]")
        acc_ms += int(round(float(sc["durasi_detik"]) * 1000))

    n_inputs = len(audio_files)
    filters.append(
        f"{''.join(mix_labels)}amix=inputs={n_inputs}:duration=longest:normalize=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    )

    merged_wav = date_dir / "audio" / "merged_norm.tmp.wav"
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "[aout]", "-ar", "44100", "-ac", "2", str(merged_wav)])
    res_mix = subprocess.run(cmd, capture_output=True, text=True)
    if res_mix.returncode != 0:
        raise RuntimeError(f"Penggabungan audio gagal:\n{res_mix.stderr}")

    out_video = date_dir / "05_video_suara.mp4"
    tmp_video = date_dir / "05_video_suara.tmp.mp4"
    res_mux = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-i",
            str(video_no_audio),
            "-i",
            str(merged_wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-shortest",
            str(tmp_video),
        ],
        capture_output=True,
        text=True,
    )
    merged_wav.unlink(missing_ok=True)
    if res_mux.returncode != 0:
        tmp_video.unlink(missing_ok=True)
        raise RuntimeError(f"Mux video+audio gagal:\n{res_mux.stderr}")
    os.replace(tmp_video, out_video)

    info = probe_video(ffprobe_bin, out_video)
    vstream = info["streams"][0]
    fmt = info["format"]
    note_line = f"- Catatan versi: {draft_note}\n" if draft_note else ""

    log_lines = [
        "STATUS: SELESAI",
        "",
        f"# Log Penggabungan Video & Suara - {date_dir.name}",
        "",
        *( [note_line.strip(), ""] if note_line else [] ),
        "## Perbandingan Durasi Scene",
        "| ID Scene | Durasi Awal (s) | Durasi Audio (s) | Durasi Baru (s) | Dirender Ulang? |",
        "| --- | --- | --- | --- | --- |",
        *dur_rows,
        "",
        "## Spesifikasi Video Akhir (`05_video_suara.mp4` via `ffprobe`)",
        f"- Resolusi: {vstream['width']}x{vstream['height']}",
        f"- FPS: {vstream['r_frame_rate']}",
        f"- Video Codec: {vstream['codec_name']} ({vstream['pix_fmt']})",
        "- Audio Codec: aac (128k)",
        "- Target Loudness: -14 LUFS",
        f"- Durasi Total: {float(fmt['duration']):.3f} detik",
        f"- Ukuran File: {int(fmt['size']) / 1024.0:.1f} KB",
    ]
    suara_log = date_dir / "08_suara_log.md"
    suara_log.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    return out_video


def main():
    parser = argparse.ArgumentParser(description="Orkestrator multi-mesin TTS Kantor Konten AI")
    parser.add_argument("--test-piper", action="store_true", help="Uji adapter Piper dengan satu kalimat pendek")
    parser.add_argument("--mode-b", type=Path, help="Jalankan Mode B pada folder harian")
    parser.add_argument("--mode-c", type=Path, help="Jalankan Mode C pada folder harian")
    parser.add_argument("--approved", action="store_true", help="Persetujuan manusia untuk mesin berkuota")
    parser.add_argument("--draft-note", type=str, default="", help="Catatan versi draf pada log")
    args = parser.parse_args()

    if args.test_piper:
        cfg = parse_suara_config()
        adapter = build_adapter("piper", cfg)
        out = Path("/tmp/test_piper_adapter.wav")
        adapter.synthesize("Halo, ini adalah uji coba suara Piper bahasa Indonesia.", out)
        dur = probe_duration(out)
        size_bytes = out.stat().st_size
        print(f"PIPER_TEST_OK path={out} duration={dur:.3f}s size={size_bytes} bytes")
        return

    if args.mode_b:
        log = run_mode_b(args.mode_b, approved=args.approved, draft_note=args.draft_note)
        print(f"MODE_B_OK log={log}")

    if args.mode_c:
        vid = run_mode_c(args.mode_c, draft_note=args.draft_note)
        print(f"MODE_C_OK video={vid}")


if __name__ == "__main__":
    main()
