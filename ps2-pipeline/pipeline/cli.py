"""Kommandozeile für die lokale PS2-Pipeline.

Meilenstein 1: validate + dry-run. Keine Modellaufrufe.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pipeline import __version__
from pipeline.config import ProjectPaths, default_project_root
from pipeline.schema import SchemaError, load_scenes_json
from pipeline.security import SecurityError
from pipeline.stages import ensure_output_dirs, plan_run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ps2-pipeline",
        description=(
            "Lokale Offline-Pipeline für erfundene PS2-Stil-Kurzvideos. "
            "Meilenstein 1: Schema-Validierung und Dry-Run."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=None,
        help="Projektwurzel (Standard: Ordner der Pipeline-Installation)",
    )
    parser.add_argument(
        "--scenes",
        type=Path,
        default=None,
        help="Pfad zu scenes.json (Standard: <project>/input/scenes.json)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Vorhandene Outputs würden neu erzeugt (im Dry-Run nur Anzeige)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Nur Plan ausgeben, keine Generierung",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Plan als JSON auf stdout",
    )
    parser.add_argument(
        "--mkdir-output",
        action="store_true",
        help="Output-Ordner anlegen (auch bei --dry-run)",
    )

    sub = parser.add_subparsers(dest="command")
    sub.add_parser("validate", help="scenes.json validieren")
    sub.add_parser("plan", help="Ausführungsplan anzeigen (Dry-Run)")
    return parser


def resolve_paths(args: argparse.Namespace) -> tuple[ProjectPaths, Path]:
    root = (args.project_root or default_project_root()).resolve()
    paths = ProjectPaths.from_root(root)
    scenes = args.scenes
    if scenes is None:
        scenes = paths.input_dir / "scenes.json"
    elif not scenes.is_absolute():
        scenes = (Path.cwd() / scenes).resolve()
    return paths, scenes


def cmd_validate(paths: ProjectPaths, scenes_path: Path) -> int:
    document = load_scenes_json(scenes_path, paths.root)
    print(
        f"OK: {len(document.scenes)} Szenen, Charakter {document.character.id!r}"
    )
    return 0


def cmd_plan(
    paths: ProjectPaths,
    scenes_path: Path,
    *,
    force: bool,
    as_json: bool,
    mkdir_output: bool,
) -> int:
    document = load_scenes_json(scenes_path, paths.root)
    if mkdir_output:
        ensure_output_dirs(document, paths)
    steps = plan_run(document, paths, force=force)
    if as_json:
        payload = [
            {
                "stage": s.stage,
                "scene_id": s.scene_id,
                "output": s.output,
                "status": s.status,
            }
            for s in steps
        ]
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        print(f"Charakter: {document.character.id}")
        print(f"Szenen: {len(document.scenes)}")
        print("--- Plan ---")
        for step in steps:
            scene = step.scene_id or "-"
            print(f"[{step.status:15}] {step.stage:8} scene={scene:6} -> {step.output}")
        print(
            "Hinweis: Meilenstein 1 führt keine Modelle aus. "
            "Echte Läufe folgen in späteren Meilensteinen."
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Ohne Unterbefehl: --dry-run oder plan
    command = args.command
    if command is None:
        if args.dry_run:
            command = "plan"
        else:
            parser.print_help()
            return 2

    try:
        paths, scenes_path = resolve_paths(args)
        if command == "validate":
            return cmd_validate(paths, scenes_path)
        if command == "plan":
            return cmd_plan(
                paths,
                scenes_path,
                force=args.force,
                as_json=args.as_json,
                mkdir_output=args.mkdir_output,
            )
        parser.error(f"Unbekannter Befehl: {command}")
        return 2
    except (SchemaError, SecurityError) as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
