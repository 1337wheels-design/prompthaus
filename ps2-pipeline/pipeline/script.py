"""Skriptstufe (lokales LLM) — Meilenstein 5.

# SICHERHEIT: Später nur Loopback (z. B. Ollama auf 127.0.0.1).
# LLM-Ausgabe nur als JSON parsen, nie ausführen.
"""

from __future__ import annotations

from pipeline.stages import stage_not_implemented


def generate_scenes_from_idea(_idea: str) -> None:
    stage_not_implemented("script")
