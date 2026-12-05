"""Stufen der Pipeline — Meilenstein 1: nur Dry-Run-Planung.

Spätere Meilensteine füllen die Stufen mit lokalen Aufrufen (ComfyUI, TTS, FFmpeg).
Keine Netzwerkaufrufe hier.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pipeline.config import ProjectPaths
from pipeline.schema import SceneDocument


@dataclass(frozen=True)
class PlannedStep:
    stage: str
    scene_id: str | None
    output: str
    status: str  # planned | skipped_exists | would_force


def plan_run(
    document: SceneDocument,
    paths: ProjectPaths,
    *,
    force: bool = False,
) -> list[PlannedStep]:
    """Erzeugt die Ausführungsreihenfolge ohne Modelle anzustossen."""
    steps: list[PlannedStep] = []

    for scene in document.scenes:
        scene_out = paths.output_dir / scene.id
        image_path = scene_out / "start.png"
        audio_path = scene_out / "voice.wav"
        video_path = scene_out / "clip.mp4"

        for stage, out in (
            ("images", image_path),
            ("voice", audio_path),
            ("video", video_path),
        ):
            exists = out.exists()
            if exists and not force:
                status = "skipped_exists"
            elif exists and force:
                status = "would_force"
            else:
                status = "planned"
            steps.append(
                PlannedStep(
                    stage=stage,
                    scene_id=scene.id,
                    output=str(out.relative_to(paths.root)),
                    status=status,
                )
            )

    final = paths.output_dir / "final.mp4"
    exists = final.exists()
    if exists and not force:
        status = "skipped_exists"
    elif exists and force:
        status = "would_force"
    else:
        status = "planned"
    steps.append(
        PlannedStep(
            stage="assemble",
            scene_id=None,
            output=str(final.relative_to(paths.root)),
            status=status,
        )
    )
    return steps


def ensure_output_dirs(document: SceneDocument, paths: ProjectPaths) -> None:
    """Legt Output-Ordner an (auch im Dry-Run optional nutzbar)."""
    paths.output_dir.mkdir(parents=True, exist_ok=True)
    for scene in document.scenes:
        (paths.output_dir / scene.id).mkdir(parents=True, exist_ok=True)


def stage_not_implemented(name: str) -> None:
    """Platzhalter für Meilensteine 2+."""
    raise NotImplementedError(
        f"Stufe {name!r} ist in Meilenstein 1 noch nicht implementiert. "
        "Nutze --dry-run."
    )
