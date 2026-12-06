#!/usr/bin/env python3
"""Rebuild control-source bundle for v27 rigid-pins experiment.

~2.15s segments, scene-matched PS2 locks at start/mid/last (skip NSFW/passenger
RGB locks), frame zips + lock_schedule + id_pack.zip.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import zipfile
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
SRC_MP4 = Path("/opt/cursor/artifacts/control_source.mp4")
ART = ROOT / "kaggle" / "artifacts"
BUNDLE = ROOT / "input" / "bundle" / "control_source"
LOCKS_DIR = ART / "locks"
HERO_DIR = BUNDLE / "hero"
ID_DIR = BUNDLE / "id"

NUM_SEGMENTS = 8
TARGET_W, TARGET_H = 480, 832
NUM_FRAMES_TARGET = 25  # ~2.08s @ 12fps
FPS_SAMPLE = 15.0
OVERLAP_S = 0.30
LOCK_RATIOS = (0.0, 0.5, 1.0)  # start / mid / last

NSFW_T = {2, 3, 4, 5, 6, 9, 10, 11}
PASSENGER_T = {14, 15, 16}
UNSAFE_T = NSFW_T | PASSENGER_T


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def ps2_stylize(im: Image.Image) -> Image.Image:
    """Scene-matched low-poly-ish still: keep layout, crush detail/palette."""
    im = im.convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
    # mild pixelation
    small = im.resize((TARGET_W // 4, TARGET_H // 4), Image.Resampling.BILINEAR)
    im = small.resize((TARGET_W, TARGET_H), Image.Resampling.NEAREST)
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.25)
    im = ImageEnhance.Sharpness(im).enhance(0.6)
    # posterize toward PS2 banding
    im = im.point(lambda x: (x // 32) * 32)
    im = im.filter(ImageFilter.SMOOTH)
    return im


def nearest_unsafe(t: float) -> bool:
    # any unsafe integer second within 0.55s
    for u in UNSAFE_T:
        if abs(t - float(u)) <= 0.55:
            return True
    return False


def extract_frame(mp4: Path, t: float, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            f"{t:.3f}",
            "-i",
            str(mp4),
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(dest),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def cut_segment(mp4: Path, start: float, dur: float, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start:.3f}",
            "-i",
            str(mp4),
            "-t",
            f"{dur:.3f}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(dest),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def dump_frames(seg_mp4: Path, frame_dir: Path) -> list[Path]:
    if frame_dir.exists():
        shutil.rmtree(frame_dir)
    frame_dir.mkdir(parents=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(seg_mp4),
            "-vf",
            f"fps={FPS_SAMPLE}",
            str(frame_dir / "f%03d.jpg"),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    paths = sorted(frame_dir.glob("f*.jpg"))
    # normalize size
    for p in paths:
        Image.open(p).convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS).save(
            p, quality=90
        )
    return paths


def zip_frames(frame_dir: Path, zip_path: Path) -> int:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(frame_dir.glob("f*.jpg")):
            zf.write(p, arcname=p.name)
    return zip_path.stat().st_size


def main() -> None:
    assert SRC_MP4.exists(), f"missing {SRC_MP4}"
    duration = probe_duration(SRC_MP4)
    seg_dur = duration / NUM_SEGMENTS
    print(f"source {duration:.3f}s → {NUM_SEGMENTS} × {seg_dur:.3f}s")

    LOCKS_DIR.mkdir(parents=True, exist_ok=True)
    HERO_DIR.mkdir(parents=True, exist_ok=True)
    tmp = Path("/opt/cursor/artifacts/rigid_pins_build")
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)

    # wipe old 4-seg zips later after writing new ones
    old_zips = list(ART.glob("control_source_s*_frames.zip"))

    segments = []
    lock_segments = []
    lock_indices = [
        int(round(r * (NUM_FRAMES_TARGET - 1))) for r in LOCK_RATIOS
    ]  # 0, 12, 24

    for i in range(NUM_SEGMENTS):
        sid = f"s{i+1:02d}"
        start = i * seg_dur
        seg_mp4 = tmp / f"{sid}.mp4"
        cut_segment(SRC_MP4, start, seg_dur, seg_mp4)
        frame_dir = tmp / f"{sid}_frames"
        frames = dump_frames(seg_mp4, frame_dir)
        zip_name = f"control_source_{sid}_frames.zip"
        zip_path = ART / zip_name
        zbytes = zip_frames(frame_dir, zip_path)

        # refresh /opt QA mirrors in-place (mount may forbid rmtree)
        art_frames = Path(f"/opt/cursor/artifacts/control_source_{sid}_frames")
        art_frames.mkdir(parents=True, exist_ok=True)
        for old in art_frames.glob("f*.jpg"):
            old.unlink(missing_ok=True)
        for p in frames:
            shutil.copy2(p, art_frames / p.name)
        shutil.copy2(seg_mp4, Path(f"/opt/cursor/artifacts/control_source_{sid}.mp4"))

        lock_frames = []
        roles = ("segment_start", "mid_scene", "segment_end")
        for li, (ratio, role) in enumerate(zip(LOCK_RATIOS, roles)):
            t = start + ratio * (seg_dur - 1e-3)
            idx = lock_indices[li]
            if role != "segment_start" and nearest_unsafe(t):
                print(f"  {sid} skip {role} @ {t:.2f}s (unsafe)")
                continue
            # s02+ start locks are runtime prev_last; still write fallback scene lock
            raw = tmp / f"{sid}_{role}_raw.jpg"
            extract_frame(SRC_MP4, min(t, duration - 0.05), raw)
            styled = ps2_stylize(Image.open(raw))
            if role == "segment_start":
                asset = f"locks/{sid}_f00.jpg"
                hero_path = HERO_DIR / f"{sid}_start.jpg"
                styled.save(hero_path, quality=92)
                styled.save(LOCKS_DIR / f"{sid}_f00.jpg", quality=92)
                if i == 0:
                    lock_frames.append(
                        {
                            "index": idx,
                            "asset": asset,
                            "source": f"hero/{sid}_start.jpg",
                            "role": role,
                            "t_s": round(t, 3),
                        }
                    )
                else:
                    lock_frames.append(
                        {
                            "index": idx,
                            "asset": "runtime:prev_last",
                            "fallback": asset,
                            "role": "bridge_from_prev",
                            "t_s": round(t, 3),
                        }
                    )
            elif role == "mid_scene":
                asset = f"locks/{sid}_mid.jpg"
                styled.save(LOCKS_DIR / f"{sid}_mid.jpg", quality=92)
                lock_frames.append(
                    {
                        "index": idx,
                        "asset": asset,
                        "source": "scene_matched_ps2",
                        "role": role,
                        "t_s": round(t, 3),
                    }
                )
            else:
                asset = f"locks/{sid}_last.jpg"
                styled.save(LOCKS_DIR / f"{sid}_last.jpg", quality=92)
                lock_frames.append(
                    {
                        "index": idx,
                        "asset": asset,
                        "source": "scene_matched_ps2",
                        "role": role,
                        "t_s": round(t, 3),
                    }
                )

        # pick soft id view by nearest clean identity anchor
        primary = "three_quarter"
        if start >= 12:
            primary = "side"
        elif start >= 7:
            primary = "front"
        elif start >= 3:
            primary = "jacket"

        seg_entry = {
            "id": sid,
            "start_s": round(start, 3),
            "duration_s": round(seg_dur, 3),
            "frames": len(frames),
            "zip": zip_name,
            "mp4_artifact": f"/opt/cursor/artifacts/control_source_{sid}.mp4",
            "zip_bytes": zbytes,
            "hero_still": f"input/bundle/control_source/hero/{sid}_start.jpg",
            "primary_id_view": primary,
            "lock_frames": lock_frames,
            "anchor_id_refs_soft": [],
        }
        segments.append(seg_entry)
        lock_segments.append(
            {
                "id": sid,
                "lock_frames": lock_frames,
                "primary_id_view": primary,
                "anchor_id_refs_soft": [],
            }
        )
        print(
            sid,
            f"{start:.2f}+{seg_dur:.2f}s",
            f"frames={len(frames)}",
            f"locks={[lf['index'] for lf in lock_frames]}",
            f"zip={zbytes}",
        )

    # remove obsolete 4-seg artifacts not in new set
    keep_zips = {s["zip"] for s in segments}
    for p in old_zips:
        if p.name not in keep_zips:
            p.unlink()
            print("removed", p.name)

    manifest = {
        "source": "control_source.mp4",
        "duration_s": duration,
        "num_segments": NUM_SEGMENTS,
        "segments": segments,
        "identity": {
            "pack": "id_pack.zip",
            "views": {
                "front": "input/bundle/control_source/id/front.jpg",
                "three_quarter": "input/bundle/control_source/id/three_quarter.jpg",
                "side": "input/bundle/control_source/id/side.jpg",
                "jacket": "input/bundle/control_source/id/jacket.jpg",
            },
            "kaggle_artifact_dir": "ps2-pipeline/kaggle/artifacts/id",
        },
        "style_anchor": "input/bundle/control_source/style/ps2_anchor.jpg",
        "overlap_frames": int(round(OVERLAP_S * 12)),
        "soft_seam_crossfade_s": OVERLAP_S,
        "feed": {
            "motion": "depth_anything_on_free_frames",
            "identity_soft": "reference_images_max_3",
            "identity_hard": "black_mask_rgb_scene_matched_locks",
            "bridge": "prev_last_as_video0_black_mask",
            "concat": "ffmpeg_xfade_soft",
        },
        "lock_schedule": "lock_schedule.json",
        "phase": "v2v_rigid_pins",
        "experiment": {
            "name": "v27_rigid_pins",
            "num_frames_target": NUM_FRAMES_TARGET,
            "lock_indices_default": lock_indices,
            "segment_duration_s": round(seg_dur, 3),
            "notes": "~2s segments; scene-matched PS2 locks; NSFW mid/last skipped",
        },
    }

    schedule = {
        "phase": "v2v_rigid_pins",
        "model_slot_rules": {
            "video_lock_frame": "scene-matched PS2 RGB (hero/prev_last/mid/last)",
            "video_free_frame": "Depth-Anything RGB",
            "mask_lock": 0,
            "mask_free": 255,
            "reference_images_max": 3,
            "bridge": "prev_last -> next video[0] + black mask",
            "concat": "xfade soft seam",
        },
        "num_frames_target": NUM_FRAMES_TARGET,
        "lock_indices_default": lock_indices,
        "soft_seam_crossfade_s": OVERLAP_S,
        "segments": lock_segments,
        "reference_images": ["front.jpg", "three_quarter.jpg", "jacket.jpg"],
        "do_not_rgb_lock": sorted(UNSAFE_T),
        "free_frame_control": "depth_anything_v2_small",
        "notes": "v27: ~2s segs; locks [0,mid,last] scene-matched; skip NSFW/passenger RGB pins",
    }

    # write manifests
    for dest in (
        ART / "control_source_manifest.json",
        BUNDLE / "manifest.json",
    ):
        dest.write_text(json.dumps(manifest, indent=2) + "\n")
    for dest in (ART / "lock_schedule.json", BUNDLE / "lock_schedule.json"):
        dest.write_text(json.dumps(schedule, indent=2) + "\n")

    # rebuild id_pack.zip
    id_pack = ART / "id_pack.zip"
    if id_pack.exists():
        id_pack.unlink()
    with zipfile.ZipFile(id_pack, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        # flat + nested id views
        for name in ("front.jpg", "three_quarter.jpg", "side.jpg", "jacket.jpg", "sheet_2x2.jpg"):
            p = ID_DIR / name
            if p.exists():
                zf.write(p, arcname=name)
                zf.write(p, arcname=f"id/{name}")
        for p in sorted(HERO_DIR.glob("s*_start.jpg")):
            zf.write(p, arcname=f"hero/{p.name}")
        for p in sorted(LOCKS_DIR.glob("s*.jpg")):
            zf.write(p, arcname=f"locks/{p.name}")
        # copy masks if present (optional)
        mask_dir = BUNDLE / "masks"
        if mask_dir.exists():
            for p in sorted(mask_dir.glob("*.png")):
                zf.write(p, arcname=f"masks/{p.name}")
        zf.writestr("lock_schedule.json", json.dumps(schedule, indent=2) + "\n")

    print("wrote", id_pack, "bytes", id_pack.stat().st_size)
    print("done phase", schedule["phase"], "segments", NUM_SEGMENTS)


if __name__ == "__main__":
    main()
