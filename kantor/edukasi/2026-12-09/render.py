"""Peluncur render harian yang memakai library komponen resmi di kantor/komponen."""

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KANTOR_ROOT = BASE_DIR.parent.parent.parent  # D:\KANTOR AI
if str(KANTOR_ROOT) not in sys.path:
    sys.path.insert(0, str(KANTOR_ROOT))

from kantor.komponen import generate_scene_previews, render_video_from_spec  # noqa: E402

SCENES_JSON = BASE_DIR / "04_scenes.json"
PREVIEWS_DIR = BASE_DIR / "previews"
OUTPUT_MP4 = BASE_DIR / "05_video.mp4"
RENDER_LOG = BASE_DIR / "05_render_log.md"


def main():
    parser = argparse.ArgumentParser(description="Render 04_scenes.json memakai kantor.komponen")
    parser.add_argument("--preview", action="store_true", help="Gambar 1 PNG pemeriksaan per scene")
    parser.add_argument("--render", action="store_true", help="Render penuh seluruh scene ke 05_video.mp4")
    parser.add_argument("--scene", type=str, help="Render ulang satu scene tertentu lalu gabung ulang")
    args = parser.parse_args()

    if args.preview:
        files = generate_scene_previews(SCENES_JSON, PREVIEWS_DIR)
        for f in files:
            print(f"Preview siap: {f}")
        return

    if args.render or args.scene:
        info = render_video_from_spec(SCENES_JSON, OUTPUT_MP4, RENDER_LOG, only_scene=args.scene)
        fmt = info["format"]
        print(f"Render selesai: {OUTPUT_MP4} ({float(fmt['duration']):.3f}s)")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
