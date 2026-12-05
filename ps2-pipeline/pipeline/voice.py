"""Sprachstufe (lokales TTS) — Meilenstein 4.

# SICHERHEIT: Keine Cloud-TTS, keine realen Personenstimmen.
"""

from __future__ import annotations

from pipeline.stages import stage_not_implemented


def synthesize_scene_voice(_scene_id: str) -> None:
    stage_not_implemented("voice")
