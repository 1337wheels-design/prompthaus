#!/usr/bin/env python3
"""Pick low-similarity safe anchors for a stable keyframe composition.

Writes keyframe_composition.json under input/bundle/control_source/ and kaggle/artifacts/.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "input" / "bundle" / "control_source"
ART = ROOT / "kaggle" / "artifacts"
MANIFEST = BUNDLE / "anchors_1fps_manifest.json"
ANCHOR_DIR = BUNDLE / "anchors_1fps_scrubbed"
FALLBACK_DIR = BUNDLE / "anchors_1fps"

# Preferred seed order: driver identity first, then structure
DEFAULT_SEED = "a01"
DEFAULT_K = 6


def load_vec(path: Path) -> np.ndarray:
  im = np.asarray(Image.open(path).convert("RGB").resize((48, 84)), dtype=np.float32) / 255.0
  patches = im.reshape(7, 12, 4, 12, 3).mean(axis=(1, 3))
  v = np.concatenate([im.mean(axis=(0, 1)), im.std(axis=(0, 1)), patches.ravel()])
  return v / (np.linalg.norm(v) + 1e-8)


def pick(seed: str, k: int, pool: list[str], D: dict, meta: dict) -> list[str]:
  sel = [seed]
  while len(sel) < k:
    best, best_score = None, 1e9
    for c in pool:
      if c in sel:
        continue
      score = max(D[c][s] for s in sel)
      role = meta[c]["role"]
      if role == "dash_screen":
        score += 0.05
      if role.startswith("passenger"):
        score += 0.01
      if score < best_score:
        best_score, best = score, c
    if best is None:
      break
    sel.append(best)
  return sel


def main() -> int:
  ap = argparse.ArgumentParser(description=__doc__)
  ap.add_argument("--seed", default=DEFAULT_SEED)
  ap.add_argument("--k", type=int, default=DEFAULT_K)
  args = ap.parse_args()

  man = json.loads(MANIFEST.read_text())
  nsfw = set(man.get("nsfw_screen_anchors") or [])
  meta = {f["id"]: f for f in man["frames"]}
  files = {}
  for fr in man["frames"]:
    for base in (ANCHOR_DIR, FALLBACK_DIR):
      p = base / fr["file"]
      if p.exists():
        files[fr["id"]] = p
        break
  if len(files) < 5:
    raise SystemExit(f"need anchors on disk, found {len(files)}")

  vecs = {aid: load_vec(p) for aid, p in files.items()}
  ids = list(vecs)
  D = {i: {} for i in ids}
  for a, b in itertools.combinations(ids, 2):
    sim = float(vecs[a] @ vecs[b])
    D[a][b] = D[b][a] = sim

  safe = [i for i in ids if i not in nsfw]
  if args.seed not in safe:
    raise SystemExit(f"seed {args.seed} not in safe set {safe}")
  selected = pick(args.seed, args.k, safe, D, meta)
  # sort by time for composition order
  ordered = sorted(selected, key=lambda i: float(meta[i]["t_s"]))

  # flip split: later half of clip (~ after sunroof/hand beat)
  flip_after_s = 11.0
  pre = [i for i in ordered if meta[i]["t_s"] < flip_after_s]
  post = [i for i in ordered if meta[i]["t_s"] >= flip_after_s]

  pairs = [(a, b, round(D[a][b], 4)) for a, b in itertools.combinations(ordered, 2)]
  avg = sum(s for *_, s in pairs) / max(len(pairs), 1)

  out = {
    "phase": "v28_keyframe_stable",
    "strategy": "lowest_mutual_similarity_among_safe_anchors",
    "seed": args.seed,
    "k": args.k,
    "avg_pairwise_similarity": round(avg, 4),
    "camera_flip_after_s": flip_after_s,
    "keyframes": [
      {
        "id": i,
        "t_s": meta[i]["t_s"],
        "role": meta[i]["role"],
        "note": meta[i].get("note"),
        "file": meta[i]["file"],
        "scrubbed": str((ANCHOR_DIR / meta[i]["file"]).as_posix())
        if (ANCHOR_DIR / meta[i]["file"]).exists()
        else str((FALLBACK_DIR / meta[i]["file"]).as_posix()),
        "camera_side": "pre_flip" if meta[i]["t_s"] < flip_after_s else "post_flip",
      }
      for i in ordered
    ],
    "pre_flip": pre,
    "post_flip": post,
    "excluded_nsfw": sorted(nsfw),
    "pairwise": [{"a": a, "b": b, "similarity": s} for a, b, s in sorted(pairs, key=lambda x: x[2])],
  }

  for dest in (
    BUNDLE / "keyframe_composition.json",
    ART / "keyframe_composition.json",
  ):
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", dest)

  print("ordered", ordered, "avg_sim", round(avg, 3))
  print("pre_flip", pre, "post_flip", post)
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
