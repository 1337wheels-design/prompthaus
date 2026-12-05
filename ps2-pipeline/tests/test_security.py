"""Tests: fremde Hosts und Pfade außerhalb des Projekts werden abgelehnt."""

from __future__ import annotations

from pathlib import Path

import pytest

from pipeline.security import SecurityError, assert_loopback_url, assert_within_project


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1:8188",
        "http://localhost:8188/prompt",
        "https://127.0.0.1/",
    ],
)
def test_loopback_urls_allowed(url: str) -> None:
    assert assert_loopback_url(url) == url


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/prompt",
        "http://192.168.1.10:8188",
        "http://10.0.0.5/",
        "http://user:pass@127.0.0.1:8188",
        "ftp://127.0.0.1/file",
    ],
)
def test_non_loopback_urls_rejected(url: str) -> None:
    with pytest.raises(SecurityError):
        assert_loopback_url(url)


def test_path_within_project(tmp_path: Path) -> None:
    root = tmp_path / "proj"
    inside = root / "input" / "a.png"
    inside.parent.mkdir(parents=True)
    inside.write_text("x", encoding="utf-8")
    assert assert_within_project(inside, root) == inside.resolve()


def test_path_outside_project_rejected(tmp_path: Path) -> None:
    root = tmp_path / "proj"
    root.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("nope", encoding="utf-8")
    with pytest.raises(SecurityError, match="außerhalb"):
        assert_within_project(outside, root)
