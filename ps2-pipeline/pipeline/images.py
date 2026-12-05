"""Bildstufe via lokales ComfyUI — Meilenstein 2.

# SICHERHEIT: Nur http://127.0.0.1:8188, siehe security.assert_loopback_url.
"""

from __future__ import annotations

from pipeline.stages import stage_not_implemented


def render_scene_image(_scene_id: str) -> None:
    stage_not_implemented("images")
