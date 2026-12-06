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
    reference_images: tuple[str, ...]


@dataclass(frozen=True)
class Scene:
    id: str
    image_prompt: str
    motion_prompt: str
    dialogue: str
    duration_seconds: float
    seed: int
    hero_still: str | None = None
    control_video: str | None = None
    subject_mask: str | None = None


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


def _optional_str(obj: dict[str, Any], key: str, ctx: str) -> str | None:
    if key not in obj or obj.get(key) is None:
        return None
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

    refs_raw = raw.get("reference_images")
    if refs_raw is None:
        reference_images: tuple[str, ...] = ()
    else:
        if not isinstance(refs_raw, list) or not refs_raw:
            raise SchemaError(
                "character.reference_images muss eine nicht-leere Liste sein"
            )
        refs: list[str] = []
        for i, item in enumerate(refs_raw):
            if not isinstance(item, str) or not item.strip():
                raise SchemaError(
                    f"character.reference_images[{i}] muss ein nicht-leerer String sein"
                )
            refs.append(item.strip())
        reference_images = tuple(refs)

    return Character(
        id=char_id,
        description=description,
        reference_image=reference_image,
        reference_images=reference_images,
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
        hero_still=_optional_str(raw, "hero_still", ctx),
        control_video=_optional_str(raw, "control_video", ctx),
        subject_mask=_optional_str(raw, "subject_mask", ctx),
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


def _assert_project_path(rel: str, project_root: Path, ctx: str) -> None:
    ref = Path(rel)
    if not ref.is_absolute():
        ref = project_root / ref
    try:
        assert_within_project(ref, project_root)
    except SecurityError as exc:
        raise SchemaError(f"{ctx}: {exc}") from exc


def load_scenes_json(path: Path, project_root: Path) -> SceneDocument:
    """Lädt ``scenes.json`` und prüft Pfade gegen das Projektverzeichnis.

    # SICHERHEIT: reference_image / reference_images / hero_still / control_video /
    # subject_mask müssen innerhalb des Projekts liegen.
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

    _assert_project_path(
        document.character.reference_image, project_root, "character.reference_image"
    )
    for i, ref in enumerate(document.character.reference_images):
        _assert_project_path(ref, project_root, f"character.reference_images[{i}]")

    for scene in document.scenes:
        if scene.hero_still:
            _assert_project_path(scene.hero_still, project_root, f"{scene.id}.hero_still")
        if scene.control_video:
            _assert_project_path(
                scene.control_video, project_root, f"{scene.id}.control_video"
            )
        if scene.subject_mask:
            _assert_project_path(
                scene.subject_mask, project_root, f"{scene.id}.subject_mask"
            )

    return document
