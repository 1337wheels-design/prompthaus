#!/usr/bin/env python3
"""Create a Meshy Image-to-3D task from a still (game-asset / hero factory).

Requires env MESHY_API_KEY (Cursor secret). Never hardcode keys.
Docs: https://docs.meshy.ai/api/v2/image-to-3d.md
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.meshy.ai/openapi/v2"


def _headers(key: str) -> dict:
  return {
    "Authorization": f"Bearer {key}",
    "Content-Type": "application/json",
  }


def image_to_data_uri(path: Path) -> str:
  raw = path.read_bytes()
  suffix = path.suffix.lower().lstrip(".")
  mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp"}.get(suffix, "png")
  b64 = base64.b64encode(raw).decode("ascii")
  return f"data:image/{mime};base64,{b64}"


def create_task(key: str, image_uri: str, polycount: int) -> dict:
  body = {
    "image_url": image_uri,
    "ai_model": "meshy-t2.5",
    "should_texture": True,
    "texture_model": "meshy-n1",
    "target_polycount": polycount,
    "target_formats": ["glb"],
  }
  req = urllib.request.Request(
    f"{API}/image-to-3d",
    data=json.dumps(body).encode(),
    headers=_headers(key),
    method="POST",
  )
  with urllib.request.urlopen(req, timeout=120) as resp:
    return json.loads(resp.read().decode())


def get_task(key: str, task_id: str) -> dict:
  req = urllib.request.Request(
    f"{API}/image-to-3d/{task_id}",
    headers=_headers(key),
    method="GET",
  )
  with urllib.request.urlopen(req, timeout=60) as resp:
    return json.loads(resp.read().decode())


def download(url: str, dest: Path) -> None:
  dest.parent.mkdir(parents=True, exist_ok=True)
  with urllib.request.urlopen(url, timeout=300) as resp:
    dest.write_bytes(resp.read())


def main() -> int:
  p = argparse.ArgumentParser(description=__doc__)
  p.add_argument("--image", required=True, type=Path, help="Input still (JPG/PNG/WebP)")
  p.add_argument("--out", type=Path, default=Path("assets/heroes/driver_red_jacket/model.glb"))
  p.add_argument("--polycount", type=int, default=6000)
  p.add_argument("--poll-s", type=float, default=8.0)
  p.add_argument("--timeout-s", type=float, default=900.0)
  args = p.parse_args()

  key = os.environ.get("MESHY_API_KEY", "").strip()
  if not key:
    print(
      "MESHY_API_KEY missing. Add it in Cursor Secrets (bound for ps2-pipeline), "
      "or export it locally. Fallback: InstantMesh on Kaggle — see docs/scalable-asset-factory.md",
      file=sys.stderr,
    )
    return 2
  if not args.image.is_file():
    print(f"image not found: {args.image}", file=sys.stderr)
    return 2

  uri = image_to_data_uri(args.image)
  try:
    created = create_task(key, uri, args.polycount)
  except urllib.error.HTTPError as e:
    print(e.read().decode() if e.fp else repr(e), file=sys.stderr)
    return 1

  task_id = created.get("result") or created.get("id") or created.get("task_id")
  if not task_id:
    print(json.dumps(created, indent=2))
    print("Could not parse task id from create response", file=sys.stderr)
    return 1
  print("task", task_id)

  t0 = time.time()
  while True:
    task = get_task(key, str(task_id))
    status = (task.get("status") or task.get("task_status") or "").upper()
    print("status", status, json.dumps({k: task.get(k) for k in ("progress", "task_error") if k in task}))
    if status in {"SUCCEEDED", "SUCCESS", "COMPLETED"}:
      # Prefer model_urls.glb when present
      urls = task.get("model_urls") or {}
      glb = urls.get("glb") or task.get("model_url")
      if not glb and isinstance(task.get("result"), dict):
        glb = (task["result"].get("model_urls") or {}).get("glb")
      if not glb:
        print(json.dumps(task, indent=2))
        print("No glb url in succeeded task", file=sys.stderr)
        return 1
      download(glb, args.out)
      meta = args.out.with_suffix(".meshy.json")
      meta.write_text(json.dumps(task, indent=2))
      print("wrote", args.out, args.out.stat().st_size, "bytes")
      return 0
    if status in {"FAILED", "ERROR", "CANCELED", "CANCELLED"}:
      print(json.dumps(task, indent=2), file=sys.stderr)
      return 1
    if time.time() - t0 > args.timeout_s:
      print("timeout waiting for Meshy task", file=sys.stderr)
      return 1
    time.sleep(args.poll_s)


if __name__ == "__main__":
  raise SystemExit(main())
