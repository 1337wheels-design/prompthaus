"""Videostufe via lokales ComfyUI / Wan — Meilenstein 3.

# SICHERHEIT: Nur Loopback-ComfyUI. Keine Cloud-Nodes.
"""

from __future__ import annotations

from pipeline.stages import stage_not_implemented


def render_scene_video(_scene_id: str) -> None:
    stage_not_implemented("video")
