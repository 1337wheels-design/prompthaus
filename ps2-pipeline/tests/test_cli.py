"""CLI Dry-Run und Validate."""

from __future__ import annotations

import json
from pathlib import Path

from pipeline.cli import main


def test_validate_ok(project_fixture: Path) -> None:
    code = main(
        [
            "--project-root",
            str(project_fixture),
            "validate",
        ]
    )
    assert code == 0


def test_dry_run_plan_json(project_fixture: Path, capsys) -> None:
    code = main(
        [
            "--project-root",
            str(project_fixture),
            "--dry-run",
            "--json",
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    stages = {row["stage"] for row in payload}
    assert {"images", "voice", "video", "assemble"} <= stages
    assert any(row["scene_id"] == "s01" for row in payload)


def test_validate_bad_scenes(tmp_path: Path) -> None:
    project = tmp_path / "p"
    (project / "input").mkdir(parents=True)
    scenes = project / "input" / "scenes.json"
    scenes.write_text('{"broken": true}', encoding="utf-8")
    code = main(["--project-root", str(project), "validate"])
    assert code == 1
