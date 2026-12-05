"""Projektpfade und Laufzeitkonfiguration.

# SICHERHEIT: Alle Pfade werden auf das Projektverzeichnis beschränkt.
# ComfyUI darf später nur über Loopback (127.0.0.1) angesprochen werden.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# Erlaubte Hosts für spätere ComfyUI-/Ollama-Clients.
ALLOWED_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})

# Standard-ComfyUI-Adresse — nur Loopback, kein --listen.
DEFAULT_COMFYUI_BASE_URL = "http://127.0.0.1:8188"


@dataclass(frozen=True)
class ProjectPaths:
    """Absolute Pfade innerhalb eines Pipeline-Projekts."""

    root: Path
    input_dir: Path
    output_dir: Path
    workflows_dir: Path

    @classmethod
    def from_root(cls, root: Path) -> "ProjectPaths":
        root = root.resolve()
        return cls(
            root=root,
            input_dir=root / "input",
            output_dir=root / "output",
            workflows_dir=root / "workflows",
        )


def default_project_root() -> Path:
    """Wurzelverzeichnis = Elternordner von ``pipeline/``."""
    return Path(__file__).resolve().parent.parent
