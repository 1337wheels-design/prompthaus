#!/usr/bin/env python3
"""Build v28 keyframe-stable bundle: strong PS2 locks at low-sim anchors.

Unlike v27 posterize-of-phone, locks remap scrubbed keyframes onto the
style/ps2_anchor + ID palette so the locked RGB reads as PS2, not photoreal.
Segments = transitions between consecutive keyframes (both ends hard-locked).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "input" / "bundle" / "control_source"
ART = ROOT / "kaggle" / "artifacts"
SRC_MP4 = Path("/opt/cursor/artifacts/control_source.mp4")
STYLE = BUNDLE / "style" / "ps2_anchor.jpg"
ID_DIR = BUNDLE / "id"
COMP = BUNDLE / "keyframe_composition.json"

TARGET_W, TARGET_H = 480, 832
NUM_FRAMES = 17  # short KF→KF transition ~1.42s @ 12fps
FPS = 12
FPS_SAMPLE = 12.0
CROSSFADE_S = 0.25


def palette_from(im: Image.Image, n: int = 32) -> np.ndarray:
  small = im.convert("RGB").resize((64, 64), Image.Resampling.BILINEAR)
  arr = np.asarray(small, dtype=np.float32).reshape(-1, 3)
  # k-means-ish via random sample + iterative assignment (no sklearn)
  rng = np.random.default_rng(0)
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
  # chunked NN to keep memory sane
  out = np.empty_like(flat)
  step = 20000
  for i in range(0, len(flat), step):
    chunk = flat[i : i + step]
    d = ((chunk[:, None, :] - centers[None, :, :]) ** 2).sum(-1)
    out[i : i + step] = centers[d.argmin(1)]
  return Image.fromarray(out.reshape(h, w, 3).astype(np.uint8), "RGB")


def strong_ps2(im: Image.Image, centers: np.ndarray) -> Image.Image:
  im = im.convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
  # stronger pixelation than v27
  cell = 6
  small = im.resize((TARGET_W // cell, TARGET_H // cell), Image.Resampling.BILINEAR)
  im = small.resize((TARGET_W, TARGET_H), Image.Resampling.NEAREST)
  im = ImageEnhance.Color(im).enhance(1.5)
  im = ImageEnhance.Contrast(im).enhance(1.4)
  im = map_to_palette(im, centers)
  im = im.point(lambda x: (x // 48) * 48)
  im = im.filter(ImageFilter.SMOOTH_MORE)
  return im


def cut_and_frames(start: float, end: float, sid: str, tmp: Path) -> tuple[Path, list[Path], int]:
  dur = max(0.35, end - start)
  seg_mp4 = tmp / f"{sid}.mp4"
  subprocess.run(
    [
      "ffmpeg", "-y", "-ss", f"{start:.3f}", "-i", str(SRC_MP4),
      "-t", f"{dur:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(seg_mp4),
    ],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
  )
  frame_dir = tmp / f"{sid}_frames"
  if frame_dir.exists():
    shutil.rmtree(frame_dir)
  frame_dir.mkdir(parents=True)
  subprocess.run(
    ["ffmpeg", "-y", "-i", str(seg_mp4), "-vf", f"fps={FPS_SAMPLE}", str(frame_dir / "f%03d.jpg")],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
  )
  paths = sorted(frame_dir.glob("f*.jpg"))
  for p in paths:
    Image.open(p).convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS).save(p, quality=90)
  zip_path = ART / f"control_source_{sid}_frames.zip"
  if zip_path.exists():
    zip_path.unlink()
  with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for p in paths:
      zf.write(p, arcname=p.name)
  return zip_path, paths, zip_path.stat().st_size


def main() -> None:
  assert SRC_MP4.exists(), f"missing {SRC_MP4}"
  assert COMP.exists(), "run pick_low_sim_anchors.py first"
  comp = json.loads(COMP.read_text())
  kfs = comp["keyframes"]
  assert len(kfs) >= 2

  # style palette from PS2 anchor + ID pack (recover chunky look vs v27 phone posterize)
  chunks = []
  for p in (STYLE, ID_DIR / "three_quarter.jpg", ID_DIR / "front.jpg", ID_DIR / "jacket.jpg"):
    if p.exists():
      chunks.append(palette_from(Image.open(p), 24 if p != STYLE else 40))
  if not chunks:
    chunks.append(palette_from(Image.open(kfs[0]["scrubbed"]), 32))
  centers = np.vstack(chunks)
  # dedupe near-duplicates
  centers = centers[np.unique(centers.astype(np.int16), axis=0, return_index=True)[1]]

  locks_dir = ART / "locks"
  locks_dir.mkdir(parents=True, exist_ok=True)
  hero_dir = BUNDLE / "hero"
  hero_dir.mkdir(parents=True, exist_ok=True)
  kf_dir = ART / "keyframes_ps2"
  if kf_dir.exists():
    shutil.rmtree(kf_dir)
  kf_dir.mkdir(parents=True)

  # build strong PS2 still per keyframe
  kf_assets = []
  for kf in kfs:
    src = Path(kf["scrubbed"])
    if not src.exists():
      src = BUNDLE / "anchors_1fps" / kf["file"]
    styled = strong_ps2(Image.open(src), centers)
    name = f"{kf['id']}_ps2.jpg"
    styled.save(kf_dir / name, quality=92)
    styled.save(locks_dir / name, quality=92)
    kf_assets.append({**kf, "ps2_asset": f"locks/{name}", "ps2_path": str(kf_dir / name)})
    print("keyframe", kf["id"], kf["t_s"], "->", name)

  tmp = Path("/tmp/keyframe_stable_build")
  if tmp.exists():
    shutil.rmtree(tmp)
  tmp.mkdir(parents=True)

  # remove stale rigid-pin zips not reused
  old = list(ART.glob("control_source_s*_frames.zip"))

  segments = []
  lock_segments = []
  for i in range(len(kf_assets) - 1):
    a, b = kf_assets[i], kf_assets[i + 1]
    sid = f"s{i+1:02d}"
    t0, t1 = float(a["t_s"]), float(b["t_s"])
    # pad slightly so depth has motion between ends
    start = max(0.0, t0)
    end = max(start + 0.5, t1)
    zip_path, frames, zbytes = cut_and_frames(start, end, sid, tmp)

    # hero still = start keyframe PS2
    hero_path = hero_dir / f"{sid}_start.jpg"
    Image.open(a["ps2_path"]).save(hero_path, quality=92)
    shutil.copy2(a["ps2_path"], locks_dir / f"{sid}_f00.jpg")
    shutil.copy2(b["ps2_path"], locks_dir / f"{sid}_last.jpg")

    lock_frames = [
      {
        "index": 0,
        "asset": "runtime:prev_last" if i else f"locks/{sid}_f00.jpg",
        "fallback": f"locks/{sid}_f00.jpg",
        "role": "keyframe_start",
        "keyframe_id": a["id"],
        "t_s": a["t_s"],
      },
      {
        "index": NUM_FRAMES - 1,
        "asset": f"locks/{sid}_last.jpg",
        "role": "keyframe_end",
        "keyframe_id": b["id"],
        "t_s": b["t_s"],
      },
    ]
    # optional mid hold of start KF for stability (first third)
    mid = NUM_FRAMES // 3
    shutil.copy2(a["ps2_path"], locks_dir / f"{sid}_mid.jpg")
    lock_frames.insert(1, {
      "index": mid,
      "asset": f"locks/{sid}_mid.jpg",
      "role": "keyframe_hold",
      "keyframe_id": a["id"],
      "t_s": a["t_s"],
    })

    seg = {
      "id": sid,
      "start_s": round(start, 3),
      "duration_s": round(end - start, 3),
      "frames": len(frames),
      "zip": zip_path.name,
      "zip_bytes": zbytes,
      "hero_still": f"input/bundle/control_source/hero/{sid}_start.jpg",
      "primary_id_view": "three_quarter" if a["t_s"] < 8 else "front",
      "from_keyframe": a["id"],
      "to_keyframe": b["id"],
      "camera_side": a.get("camera_side"),
      "lock_frames": lock_frames,
    }
    segments.append(seg)
    lock_segments.append({
      "id": sid,
      "lock_frames": lock_frames,
      "primary_id_view": seg["primary_id_view"],
      "from_keyframe": a["id"],
      "to_keyframe": b["id"],
    })
    print(sid, f"{a['id']}@{a['t_s']} → {b['id']}@{b['t_s']}", "frames", len(frames), "locks", [lf["index"] for lf in lock_frames])

  keep = {s["zip"] for s in segments}
  for p in old:
    if p.name not in keep:
      p.unlink()
      print("removed", p.name)

  duration = float(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=nw=1:nk=1", str(SRC_MP4),
  ], text=True).strip())

  manifest = {
    "source": "control_source.mp4",
    "duration_s": duration,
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
    },
    "style_anchor": "input/bundle/control_source/style/ps2_anchor.jpg",
    "keyframe_composition": "keyframe_composition.json",
    "soft_seam_crossfade_s": CROSSFADE_S,
    "feed": {
      "motion": "depth_anything_on_free_frames",
      "identity_soft": "reference_images_max_3",
      "identity_hard": "black_mask_ps2_keyframes_both_ends",
      "bridge": "prev_last_as_video0_black_mask",
      "concat": "ffmpeg_xfade_soft",
      "stabilization": "keyframe_to_keyframe_only_no_full_shake_restyle",
    },
    "phase": "v2v_keyframe_stable",
    "experiment": {
      "name": "v28_keyframe_stable",
      "num_frames_target": NUM_FRAMES,
      "lock_indices_default": [0, NUM_FRAMES // 3, NUM_FRAMES - 1],
      "notes": "Strong PS2 locks at low-sim anchors; short KF→KF transitions; NSFW excluded",
    },
  }

  schedule = {
    "phase": "v2v_keyframe_stable",
    "model_slot_rules": {
      "video_lock_frame": "strong PS2 RGB keyframe (palette-mapped, not phone posterize)",
      "video_free_frame": "Depth-Anything RGB",
      "mask_lock": 0,
      "mask_free": 255,
      "reference_images_max": 3,
      "bridge": "prev_last -> next video[0] + black mask",
      "concat": "xfade soft seam",
    },
    "num_frames_target": NUM_FRAMES,
    "lock_indices_default": [0, NUM_FRAMES // 3, NUM_FRAMES - 1],
    "soft_seam_crossfade_s": CROSSFADE_S,
    "segments": lock_segments,
    "reference_images": ["front.jpg", "three_quarter.jpg", "jacket.jpg"],
    "keyframe_composition": comp,
    "free_frame_control": "depth_anything_v2_small",
    "notes": "v28: recover PS2 look via style-palette locks; stabilize via KF→KF only",
  }

  for dest in (ART / "control_source_manifest.json", BUNDLE / "manifest.json"):
    dest.write_text(json.dumps(manifest, indent=2) + "\n")
  for dest in (ART / "lock_schedule.json", BUNDLE / "lock_schedule.json"):
    dest.write_text(json.dumps(schedule, indent=2) + "\n")
  # keep composition in artifacts
  shutil.copy2(COMP, ART / "keyframe_composition.json")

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
    # only locks referenced
    keep_locks = set()
    for seg in lock_segments:
      for lf in seg["lock_frames"]:
        for key in ("asset", "fallback"):
          a = lf.get(key)
          if a and a.startswith("locks/"):
            keep_locks.add(Path(a).name)
    for p in sorted(locks_dir.glob("*.jpg")):
      if p.name in keep_locks or p.name.endswith("_ps2.jpg"):
        zf.write(p, arcname=f"locks/{p.name}")
    zf.writestr("lock_schedule.json", json.dumps(schedule, indent=2) + "\n")
    zf.writestr("keyframe_composition.json", json.dumps(comp, indent=2) + "\n")

  # stills-only crossfade preview (no GPU) for PS2 look check
  stills = [Image.open(a["ps2_path"]).convert("RGB") for a in kf_assets]
  preview = Path("/opt/cursor/artifacts/v28_keyframes_ps2_preview.mp4")
  preview_dir = tmp / "preview_frames"
  preview_dir.mkdir(exist_ok=True)
  # hold each KF ~0.6s then 0.25s blend
  hold = 8
  blend = 4
  idx = 0
  for i, im in enumerate(stills):
    for _ in range(hold):
      im.save(preview_dir / f"p{idx:04d}.jpg", quality=90)
      idx += 1
    if i < len(stills) - 1:
      nxt = stills[i + 1]
      a0 = np.asarray(im, dtype=np.float32)
      a1 = np.asarray(nxt, dtype=np.float32)
      for b in range(1, blend + 1):
        t = b / (blend + 1)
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
