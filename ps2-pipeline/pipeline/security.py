"""Sicherheitsprüfungen für Hosts und Pfade.

# SICHERHEIT: Dieses Modul blockiert jegliche Nicht-Loopback-Hosts und
# Pfade außerhalb des Projektordners. Es darf keine Secrets lesen.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse

from pipeline.config import ALLOWED_LOOPBACK_HOSTS


class SecurityError(ValueError):
    """Verstoß gegen lokale Sicherheitsregeln."""


def assert_loopback_url(url: str) -> str:
    """Erlaubt nur http(s)://127.0.0.1|localhost|::1 ohne Userinfo.

    # SICHERHEIT: Fremde Hosts und Credentials in der URL werden abgelehnt.
    """
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise SecurityError(f"Nur http/https erlaubt, nicht {parsed.scheme!r}")
    if parsed.username or parsed.password:
        raise SecurityError("URL darf keine Zugangsdaten enthalten")
    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_LOOPBACK_HOSTS:
        raise SecurityError(
            f"Host {host!r} ist kein Loopback. Erlaubt: {sorted(ALLOWED_LOOPBACK_HOSTS)}"
        )
    return url


def assert_within_project(path: Path, project_root: Path) -> Path:
    """Stellt sicher, dass ``path`` unter ``project_root`` liegt.

    # SICHERHEIT: Verhindert Path-Traversal zu Dateien außerhalb des Projekts.
    """
    root = project_root.resolve()
    resolved = path.resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise SecurityError(
            f"Pfad {resolved} liegt außerhalb des Projektordners {root}"
        ) from exc
    return resolved
