"""Pytest-Fixtures: Kopie der Beispiel-Projektdateien in ein Temp-Verzeichnis."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

REPO_PIPELINE_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def project_fixture(tmp_path: Path) -> Path:
    dest = tmp_path / "ps2-project"
    shutil.copytree(
        REPO_PIPELINE_ROOT / "input",
        dest / "input",
    )
    (dest / "output").mkdir()
    (dest / "workflows").mkdir()
    # Platzhalter-Referenzbild (Inhalt egal, Pfad muss existieren dürfen)
    (dest / "input" / "figur_a_sheet.png").write_bytes(
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        b"\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
        b"\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N"
        b"\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    return dest
