#!/usr/bin/env python3
"""Extract staged-rebuild lock stills from the Autobahn skit screen recording.

Beats match the shot-reverse-shot grammar (not continuous phone V2V).
Crops screen-recording chrome (top clock / bottom mute bar) when possible.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SKIT = ROOT / "input" / "skit_autobahn"
SRC = SKIT / "source_demo.mp4"
OUT = SKIT / "locks"
ART = ROOT / "kaggle" / "artifacts" / "skit_locks"
STYLE = ROOT / "input" / "bundle" / "control_source" / "style" / "ps2_anchor.jpg"

TARGET_W, TARGET_H = 480, 832

# shot list from videoReview of ScreenRecording_12-08
SHOTS = [
  {"id": "k00_grab", "t_s": 0.5, "camera": "driver_side_to_front_passenger", "role": "front_passenger_grab", "cast": ["front_passenger"]},
  {"id": "k02_driver", "t_s": 2.5, "camera": "hood_dash_to_driver", "role": "driver_identity", "cast": ["driver", "back_left"]},
  {"id": "k04_rear_shock", "t_s": 4.2, "camera": "front_to_rear_medium", "role": "back_left_reaction", "cast": ["back_left"]},
  {"id": "k05_midback_pov", "t_s": 5.5, "camera": "middle_back_forward", "role": "master_cabin_pov", "cast": ["front_passenger", "driver"], "primary": True},
  {"id": "k07_rear_cu", "t_s": 7.5, "camera": "rear_closeup", "role": "back_left_cu", "cast": ["back_left"]},
  {"id": "k09_driver_profile", "t_s": 9.5, "camera": "console_side_driver", "role": "driver_profile", "cast": ["driver"]},
  {"id": "k11_ots_glare", "t_s": 11.0, "camera": "over_driver_shoulder", "role": "front_passenger_glare", "cast": ["front_passenger", "driver"]},
]


def palette_from(im: Image.Image, n: int = 40) -> np.ndarray:
  small = im.convert("RGB").resize((64, 64), Image.Resampling.BILINEAR)
  arr = np.asarray(small, dtype=np.float32).reshape(-1, 3)
  rng = np.random.default_rng(1)
  centers = arr[rng.choice(len(arr), size=min(n, len(arr)), replace=False)]
  for _ in range(8):
    d = ((arr[:, None, :] - centers[None, :, :]) ** 2).sum(-1)
    labels = d.argmin(1)
    for i in range(len(centers)):
      m = labels == i
      if m.any():
        centers[i] = arr[m].mean(0)
  return centers


def map_to_palette(im: Image.Image, centers: np.ndarray) -> Image.Image:
  arr = np.asarray(im.convert("RGB"), dtype=np.float32)
  h, w, _ = arr.shape
  flat = arr.reshape(-1, 3)
  out = np.empty_like(flat)
  step = 20000
  for i in range(0, len(flat), step):
    chunk = flat[i : i + step]
    d = ((chunk[:, None, :] - centers[None, :, :]) ** 2).sum(-1)
    out[i : i + step] = centers[d.argmin(1)]
  return Image.fromarray(out.reshape(h, w, 3).astype(np.uint8), "RGB")


def crop_chrome(im: Image.Image) -> Image.Image:
  """Drop top clock / bottom mute bar from iOS screen recording."""
  w, h = im.size
  top = int(h * 0.06)
  bottom = int(h * 0.94)
  left = int(w * 0.01)
  right = int(w * 0.99)
  return im.crop((left, top, right, bottom))


def strong_ps2(im: Image.Image, centers: np.ndarray) -> Image.Image:
  im = crop_chrome(im).convert("RGB")
  # portrait target for Wan continuity with prior pipeline
  im = im.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
  cell = 5
  small = im.resize((TARGET_W // cell, TARGET_H // cell), Image.Resampling.BILINEAR)
  im = small.resize((TARGET_W, TARGET_H), Image.Resampling.NEAREST)
  im = ImageEnhance.Color(im).enhance(1.35)
  im = ImageEnhance.Contrast(im).enhance(1.3)
  im = map_to_palette(im, centers)
  im = im.point(lambda x: (x // 40) * 40)
  return im.filter(ImageFilter.SMOOTH)


def grab_frame(t_s: float, dest: Path) -> None:
  dest.parent.mkdir(parents=True, exist_ok=True)
  subprocess.run(
    [
      "ffmpeg", "-y", "-ss", f"{t_s:.3f}", "-i", str(SRC),
      "-frames:v", "1", "-q:v", "2", str(dest),
    ],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
  )


def main() -> int:
  assert SRC.exists(), f"missing {SRC}"
  OUT.mkdir(parents=True, exist_ok=True)
  ART.mkdir(parents=True, exist_ok=True)

  if STYLE.exists():
    centers = palette_from(Image.open(STYLE), 40)
  else:
    # bootstrap from first frame
    tmp = OUT / "_tmp.jpg"
    grab_frame(0.5, tmp)
    centers = palette_from(Image.open(tmp), 40)
    tmp.unlink(missing_ok=True)

  assets = []
  for shot in SHOTS:
    raw = OUT / f"{shot['id']}_raw.jpg"
    ps2 = OUT / f"{shot['id']}_ps2.jpg"
    grab_frame(shot["t_s"], raw)
    styled = strong_ps2(Image.open(raw), centers)
    styled.save(ps2, quality=92)
    styled.save(ART / ps2.name, quality=92)
    Image.open(raw).save(ART / raw.name, quality=90)
    entry = {**shot, "raw": str(raw.relative_to(ROOT)), "ps2": str(ps2.relative_to(ROOT))}
    assets.append(entry)
    print(shot["id"], f"@{shot['t_s']}", "->", ps2.name)

  meta = {
    "source": "input/skit_autobahn/source_demo.mp4",
    "source_note": "Compressed demo of ScreenRecording_12-08 Autobahn skit; style+shot grammar reference",
    "phase": "v29_staged_rebuild",
    "target_w": TARGET_W,
    "target_h": TARGET_H,
    "shots": assets,
    "missing_for_five_up": ["back_center", "back_right", "console_phone_prop"],
    "primary_master": "k05_midback_pov",
  }
  for dest in (SKIT / "shot_list.json", ART / "shot_list.json", ROOT / "kaggle" / "artifacts" / "skit_shot_list.json"):
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(meta, indent=2) + "\n")
  print("wrote", len(assets), "shots")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
