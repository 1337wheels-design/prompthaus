"""Tests für scenes.json-Validierung."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pipeline.schema import SchemaError, load_scenes_json, parse_scene_document


VALID = {
    "character": {
        "id": "figur_a",
        "description": "erfundene Figur",
        "reference_image": "input/figur_a_sheet.png",
    },
    "style": "PS2 low poly",
    "scenes": [
        {
            "id": "s01",
            "image_prompt": "steht vor Kiosk",
            "motion_prompt": "hebt Hand",
            "dialogue": "Hallo.",
            "duration_seconds": 5,
            "seed": 1,
        }
    ],
}


def test_parse_valid_document() -> None:
    doc = parse_scene_document(VALID)
    assert doc.character.id == "figur_a"
    assert len(doc.scenes) == 1


def test_rejects_bad_id() -> None:
    bad = json.loads(json.dumps(VALID))
    bad["character"]["id"] = "Figur-A"
    with pytest.raises(SchemaError, match="id"):
        parse_scene_document(bad)


def test_rejects_duplicate_scene_ids() -> None:
    bad = json.loads(json.dumps(VALID))
    bad["scenes"].append(dict(bad["scenes"][0]))
    with pytest.raises(SchemaError, match="eindeutig"):
        parse_scene_document(bad)


def test_rejects_duration_out_of_range() -> None:
    bad = json.loads(json.dumps(VALID))
    bad["scenes"][0]["duration_seconds"] = 99
    with pytest.raises(SchemaError, match="duration"):
        parse_scene_document(bad)


def test_load_rejects_reference_outside_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = tmp_path / "proj"
    (project / "input").mkdir(parents=True)
    scenes = {
        **VALID,
        "character": {
            **VALID["character"],
            "reference_image": "../outside.png",
        },
    }
    scenes_path = project / "input" / "scenes.json"
    scenes_path.write_text(json.dumps(scenes), encoding="utf-8")
    with pytest.raises(SchemaError, match="außerhalb"):
        load_scenes_json(scenes_path, project)


def test_load_sample_scenes(project_fixture: Path) -> None:
    doc = load_scenes_json(project_fixture / "input" / "scenes.json", project_fixture)
    assert len(doc.scenes) == 3
