"""Schnitt mit FFmpeg — Meilenstein 4.

# SICHERHEIT: FFmpeg immer mit Argumentliste aufrufen, nie shell=True.
"""

from __future__ import annotations

from pipeline.stages import stage_not_implemented


def assemble_final(_force: bool = False) -> None:
    stage_not_implemented("assemble")
