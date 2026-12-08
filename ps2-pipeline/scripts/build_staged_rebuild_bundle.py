#!/usr/bin/env python3
"""Build v29 staged-rebuild bundle: hold-heavy shots from skit locks.

Unlike v28 KF→KF morph, each segment is mostly black-mask hold of one PS2 still
with a tiny free window (optional micro motion). Concat = soft cuts / short xfade.
Also writes a stills-only assembly mp4 for QA without GPU.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKIT = ROOT / "input" / "skit_autobahn"
SHOTS = SKIT / "shot_list.json"
ART = ROOT / "kaggle" / "artifacts"
BUNDLE = ROOT / "input" / "bundle" / "control_source"
ID_DIR = BUNDLE / "id"
STYLE = BUNDLE / "style" / "ps2_anchor.jpg"

TARGET_W, TARGET_H = 480, 832
NUM_FRAMES = 17
HOLD_LOCK_INDICES = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16]  # free only mid ~8
CROSSFADE_S = 0.15
HOLD_FRAMES_PREVIEW = 10
BLEND_FRAMES_PREVIEW = 3


def main() -> None:
  assert SHOTS.exists(), "run extract_skit_locks.py first"
  meta = json.loads(SHOTS.read_text())
  shots = meta["shots"]
  assert len(shots) >= 2

  locks_dir = ART / "locks"
  locks_dir.mkdir(parents=True, exist_ok=True)
  hero_dir = BUNDLE / "hero"
  hero_dir.mkdir(parents=True, exist_ok=True)
  staged_dir = ART / "staged_holds"
  if staged_dir.exists():
    shutil.rmtree(staged_dir)
  staged_dir.mkdir(parents=True)

  # purge old KF→KF zips that confuse Kaggle
  for p in ART.glob("control_source_s*_frames.zip"):
    p.unlink()
    print("removed", p.name)

  segments = []
  lock_segments = []
  for i, shot in enumerate(shots):
    sid = f"s{i+1:02d}"
    src = ROOT / shot["ps2"]
    im = Image.open(src).convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)

    # hold frames = same still repeated (depth will be flat; free mid frame is still the still for now)
    frame_dir = staged_dir / sid
    frame_dir.mkdir()
    paths = []
    for fi in range(NUM_FRAMES):
      p = frame_dir / f"f{fi+1:03d}.jpg"
      im.save(p, quality=90)
      paths.append(p)

    zip_path = ART / f"control_source_{sid}_frames.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
      for p in paths:
        zf.write(p, arcname=p.name)

    # locks: all indices except free mid
    free_idx = NUM_FRAMES // 2
    im.save(locks_dir / f"{sid}_hold.jpg", quality=92)
    im.save(locks_dir / f"{sid}_f00.jpg", quality=92)
    im.save(locks_dir / f"{sid}_last.jpg", quality=92)
    im.save(hero_dir / f"{sid}_start.jpg", quality=92)

    lock_frames = []
    for idx in range(NUM_FRAMES):
      if idx == free_idx:
        continue
      lock_frames.append({
        "index": idx,
        "asset": f"locks/{sid}_hold.jpg",
        "role": "hold",
        "shot_id": shot["id"],
      })
    # ensure first is bridge-capable for seg>1
    if i > 0:
      lock_frames[0] = {
        "index": 0,
        "asset": "runtime:prev_last",
        "fallback": f"locks/{sid}_hold.jpg",
        "role": "bridge_or_hold",
        "shot_id": shot["id"],
      }

    seg = {
      "id": sid,
      "start_s": float(shot["t_s"]),
      "duration_s": round(NUM_FRAMES / 12, 3),
      "frames": NUM_FRAMES,
      "zip": zip_path.name,
      "zip_bytes": zip_path.stat().st_size,
      "hero_still": f"input/bundle/control_source/hero/{sid}_start.jpg",
      "primary_id_view": "three_quarter" if "driver" in shot.get("cast", []) else "front",
      "shot_id": shot["id"],
      "camera": shot["camera"],
      "role": shot["role"],
      "cast": shot.get("cast", []),
      "lock_frames": lock_frames,
      "free_indices": [free_idx],
      "hold_heavy": True,
    }
    segments.append(seg)
    lock_segments.append({
      "id": sid,
      "shot_id": shot["id"],
      "lock_frames": lock_frames,
      "free_indices": [free_idx],
      "primary_id_view": seg["primary_id_view"],
      "camera": shot["camera"],
    })
    print(sid, shot["id"], "locks", len(lock_frames), "free", free_idx)

  manifest = {
    "source": "skit_autobahn/source_demo.mp4",
    "duration_s": float(shots[-1]["t_s"]) + 1.0,
    "num_segments": len(segments),
    "segments": segments,
    "identity": {
      "pack": "id_pack.zip",
      "views": {
        "front": "input/bundle/control_source/id/front.jpg",
        "three_quarter": "input/bundle/control_source/id/three_quarter.jpg",
        "side": "input/bundle/control_source/id/side.jpg",
        "jacket": "input/bundle/control_source/id/jacket.jpg",
      },
      "note": "Skit cast differs from red-jacket phone hero; refs optional soft only",
    },
    "style_anchor": "input/bundle/control_source/style/ps2_anchor.jpg",
    "shot_list": "input/skit_autobahn/shot_list.json",
    "soft_seam_crossfade_s": CROSSFADE_S,
    "feed": {
      "motion": "hold_heavy_single_free_frame",
      "identity_soft": "reference_images_max_3_optional",
      "identity_hard": "black_mask_ps2_hold_almost_all_frames",
      "bridge": "prev_last_as_video0_black_mask",
      "concat": "ffmpeg_xfade_soft_or_hard_cut",
      "stabilization": "staged_shot_holds_not_continuous_v2v",
    },
    "phase": "v2v_staged_rebuild",
    "experiment": {
      "name": "v29_staged_rebuild",
      "num_frames_target": NUM_FRAMES,
      "notes": "Hold-heavy PS2 stills from Autobahn skit shot list; InstantMesh later; Meshy declined",
    },
  }

  schedule = {
    "phase": "v2v_staged_rebuild",
    "model_slot_rules": {
      "video_lock_frame": "strong PS2 RGB hold still from skit beat",
      "video_free_frame": "same still or mild depth (micro motion only)",
      "mask_lock": 0,
      "mask_free": 255,
      "reference_images_max": 3,
      "bridge": "prev_last -> next video[0] + black mask",
      "concat": "xfade soft seam short",
    },
    "num_frames_target": NUM_FRAMES,
    "lock_indices_default": HOLD_LOCK_INDICES,
    "soft_seam_crossfade_s": CROSSFADE_S,
    "segments": lock_segments,
    "reference_images": ["front.jpg", "three_quarter.jpg", "jacket.jpg"],
    "shot_list": meta,
    "free_frame_control": "hold_or_depth_anything_v2_small",
    "notes": "v29: staged rebuild — shot grammar from skit; hold-heavy; no Meshy",
  }

  for dest in (ART / "control_source_manifest.json", BUNDLE / "manifest.json"):
    dest.write_text(json.dumps(manifest, indent=2) + "\n")
  for dest in (ART / "lock_schedule.json", BUNDLE / "lock_schedule.json"):
    dest.write_text(json.dumps(schedule, indent=2) + "\n")

  # id_pack with staged locks + shot list
  id_pack = ART / "id_pack.zip"
  if id_pack.exists():
    id_pack.unlink()
  with zipfile.ZipFile(id_pack, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for name in ("front.jpg", "three_quarter.jpg", "side.jpg", "jacket.jpg", "sheet_2x2.jpg"):
      p = ID_DIR / name
      if p.exists():
        zf.write(p, arcname=name)
        zf.write(p, arcname=f"id/{name}")
    if STYLE.exists():
      zf.write(STYLE, arcname="style/ps2_anchor.jpg")
    for p in sorted(hero_dir.glob("s*_start.jpg")):
      zf.write(p, arcname=f"hero/{p.name}")
    for p in sorted(locks_dir.glob("s*_hold.jpg")):
      zf.write(p, arcname=f"locks/{p.name}")
    for p in sorted(locks_dir.glob("s*_f00.jpg")):
      zf.write(p, arcname=f"locks/{p.name}")
    for p in sorted(locks_dir.glob("s*_last.jpg")):
      zf.write(p, arcname=f"locks/{p.name}")
    # also include named skit ps2 stills
    for shot in shots:
      p = ROOT / shot["ps2"]
      if p.exists():
        zf.write(p, arcname=f"skit_locks/{p.name}")
    zf.writestr("lock_schedule.json", json.dumps(schedule, indent=2) + "\n")
    zf.writestr("shot_list.json", json.dumps(meta, indent=2) + "\n")

  # stills-only assembly (no GPU) — primary QA artifact for look
  preview = Path("/opt/cursor/artifacts/v29_staged_holds_preview.mp4")
  preview_dir = Path("/tmp/staged_preview_frames")
  if preview_dir.exists():
    shutil.rmtree(preview_dir)
  preview_dir.mkdir()
  idx = 0
  stills = [Image.open(ROOT / s["ps2"]).convert("RGB").resize((TARGET_W, TARGET_H)) for s in shots]
  for i, im in enumerate(stills):
    for _ in range(HOLD_FRAMES_PREVIEW):
      im.save(preview_dir / f"p{idx:04d}.jpg", quality=90)
      idx += 1
    if i < len(stills) - 1:
      import numpy as np
      a0 = np.asarray(im, dtype=np.float32)
      a1 = np.asarray(stills[i + 1], dtype=np.float32)
      for b in range(1, BLEND_FRAMES_PREVIEW + 1):
        t = b / (BLEND_FRAMES_PREVIEW + 1)
        mix = Image.fromarray((a0 * (1 - t) + a1 * t).astype(np.uint8))
        mix.save(preview_dir / f"p{idx:04d}.jpg", quality=90)
        idx += 1
  subprocess.run(
    ["ffmpeg", "-y", "-framerate", "12", "-i", str(preview_dir / "p%04d.jpg"),
     "-c:v", "libx264", "-pix_fmt", "yuv420p", str(preview)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
  )
  print("preview", preview, preview.stat().st_size)
  print("id_pack", id_pack.stat().st_size, "segments", len(segments))


if __name__ == "__main__":
  main()
