"""Validierung von ``scenes.json``.

Kein externes Schema-Paket nötig (Meilenstein 1). LLM-Ausgaben später nur hier
als JSON parsen — niemals ausführen.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pipeline.security import SecurityError, assert_within_project

ID_PATTERN = re.compile(r"^[a-z0-9_]+$")


class SchemaError(ValueError):
    """``scenes.json`` entspricht nicht dem erwarteten Format."""


@dataclass(frozen=True)
class Character:
    id: str
    description: str
    reference_image: str


@dataclass(frozen=True)
class Scene:
    id: str
    image_prompt: str
    motion_prompt: str
    dialogue: str
    duration_seconds: float
    seed: int


@dataclass(frozen=True)
class SceneDocument:
    character: Character
    style: str
    scenes: tuple[Scene, ...]


def _require_str(obj: dict[str, Any], key: str, ctx: str) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SchemaError(f"{ctx}: Feld {key!r} muss ein nicht-leerer String sein")
    return value.strip()


def _require_id(value: str, ctx: str) -> str:
    if not ID_PATTERN.fullmatch(value):
        raise SchemaError(
            f"{ctx}: id {value!r} darf nur [a-z0-9_] enthalten"
        )
    return value


def _parse_character(raw: Any) -> Character:
    if not isinstance(raw, dict):
        raise SchemaError("character muss ein Objekt sein")
    char_id = _require_id(_require_str(raw, "id", "character"), "character")
    description = _require_str(raw, "description", "character")
    reference_image = _require_str(raw, "reference_image", "character")
    return Character(
        id=char_id,
        description=description,
        reference_image=reference_image,
    )


def _parse_scene(raw: Any, index: int) -> Scene:
    ctx = f"scenes[{index}]"
    if not isinstance(raw, dict):
        raise SchemaError(f"{ctx} muss ein Objekt sein")
    scene_id = _require_id(_require_str(raw, "id", ctx), ctx)
    image_prompt = _require_str(raw, "image_prompt", ctx)
    motion_prompt = _require_str(raw, "motion_prompt", ctx)
    dialogue = _require_str(raw, "dialogue", ctx)

    duration = raw.get("duration_seconds")
    if not isinstance(duration, (int, float)) or isinstance(duration, bool):
        raise SchemaError(f"{ctx}: duration_seconds muss eine Zahl sein")
    if duration <= 0 or duration > 30:
        raise SchemaError(f"{ctx}: duration_seconds muss in (0, 30] liegen")

    seed = raw.get("seed")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise SchemaError(f"{ctx}: seed muss eine Ganzzahl sein")

    return Scene(
        id=scene_id,
        image_prompt=image_prompt,
        motion_prompt=motion_prompt,
        dialogue=dialogue,
        duration_seconds=float(duration),
        seed=seed,
    )


def parse_scene_document(data: Any) -> SceneDocument:
    """Parst und validiert ein bereits geladenes JSON-Objekt."""
    if not isinstance(data, dict):
        raise SchemaError("Root muss ein Objekt sein")

    character = _parse_character(data.get("character"))
    style = _require_str(data, "style", "root")

    scenes_raw = data.get("scenes")
    if not isinstance(scenes_raw, list) or not scenes_raw:
        raise SchemaError("scenes muss eine nicht-leere Liste sein")

    scenes = tuple(_parse_scene(item, i) for i, item in enumerate(scenes_raw))
    ids = [s.id for s in scenes]
    if len(ids) != len(set(ids)):
        raise SchemaError("Scene-IDs müssen eindeutig sein")

    return SceneDocument(character=character, style=style, scenes=scenes)


def load_scenes_json(path: Path, project_root: Path) -> SceneDocument:
    """Lädt ``scenes.json`` und prüft Pfade gegen das Projektverzeichnis.

    # SICHERHEIT: reference_image muss innerhalb des Projekts liegen.
    # Dialog-/Prompt-Inhalte werden nicht geloggt.
    """
    safe_path = assert_within_project(path, project_root)
    try:
        text = safe_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SchemaError(f"Kann Datei nicht lesen: {safe_path}") from exc

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise SchemaError(f"Ungültiges JSON: {exc}") from exc

    document = parse_scene_document(data)

    ref = Path(document.character.reference_image)
    if not ref.is_absolute():
        ref = project_root / ref
    try:
        assert_within_project(ref, project_root)
    except SecurityError as exc:
        raise SchemaError(str(exc)) from exc

    return document
