"""Library komponen render video edukasi vertikal bergaya cutaway/motion graphics."""

from .mesin_render import (
    COMPONENT_REGISTRY,
    find_executable,
    generate_scene_previews,
    probe_video,
    render_component_frame,
    render_video_from_spec,
)
from .tema import FPS, HEIGHT, PALETTE, SAFE_BOTTOM, SAFE_TOP, SAFE_Y_MAX, WIDTH

__all__ = [
    "COMPONENT_REGISTRY",
    "FPS",
    "HEIGHT",
    "PALETTE",
    "SAFE_BOTTOM",
    "SAFE_TOP",
    "SAFE_Y_MAX",
    "WIDTH",
    "find_executable",
    "generate_scene_previews",
    "probe_video",
    "render_component_frame",
    "render_video_from_spec",
]
