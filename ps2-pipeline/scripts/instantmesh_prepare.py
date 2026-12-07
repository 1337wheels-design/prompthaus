#!/usr/bin/env python3
"""Prepare InstantMesh inputs from staged skit locks (Meshy declined).

Writes assets/instantmesh_queue.json listing concept stills to lift to GLB
on Kaggle InstantMesh (or local). Does not call any paid API.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "input" / "skit_autobahn" / "shot_list.json"
OUT = ROOT / "assets" / "instantmesh_queue.json"


def main() -> int:
  meta = json.loads(SHOTS.read_text()) if SHOTS.exists() else {"shots": []}
  by_id = {s["id"]: s for s in meta.get("shots", [])}

  queue = {
    "provider": "instantmesh_kaggle",
    "meshy": "declined",
    "poly_budget": 6000,
    "jobs": [
      {
        "hero_id": "skit_driver",
        "seat": "front_driver",
        "source": by_id.get("k02_driver", {}).get("ps2") or by_id.get("k09_driver_profile", {}).get("ps2"),
        "alt": by_id.get("k09_driver_profile", {}).get("ps2"),
        "status": "queued_for_instantmesh",
      },
      {
        "hero_id": "skit_front_passenger",
        "seat": "front_passenger",
        "source": by_id.get("k00_grab", {}).get("ps2") or by_id.get("k11_ots_glare", {}).get("ps2"),
        "alt": by_id.get("k05_midback_pov", {}).get("ps2"),
        "status": "queued_for_instantmesh",
      },
      {
        "hero_id": "skit_back_left",
        "seat": "back_left",
        "source": by_id.get("k04_rear_shock", {}).get("ps2") or by_id.get("k07_rear_cu", {}).get("ps2"),
        "alt": by_id.get("k07_rear_cu", {}).get("ps2"),
        "status": "queued_for_instantmesh",
      },
      {
        "hero_id": "skit_back_center",
        "seat": "back_center",
        "source": None,
        "status": "needs_concept_still",
        "notes": "Not in skit; invent PS2 still then InstantMesh",
      },
      {
        "hero_id": "skit_back_right",
        "seat": "back_right",
        "source": None,
        "status": "needs_concept_still",
      },
      {
        "hero_id": "cabin_proxy",
        "seat": None,
        "source": by_id.get("k05_midback_pov", {}).get("ps2"),
        "status": "queued_for_instantmesh_or_blender_blockout",
        "poly_budget": 2000,
      },
      {
        "hero_id": "console_phone",
        "seat": None,
        "source": None,
        "status": "needs_concept_still",
        "notes": "Safe screen texture only; never NSFW plate",
        "poly_budget": 800,
      },
    ],
  }
  OUT.parent.mkdir(parents=True, exist_ok=True)
  OUT.write_text(json.dumps(queue, indent=2) + "\n")
  print("wrote", OUT, "jobs", len(queue["jobs"]))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
