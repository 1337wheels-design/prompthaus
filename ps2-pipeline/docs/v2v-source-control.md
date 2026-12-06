# V2V source control (exact user clip → PS2 restyle)

Stand: 2026-12-05

## Intent

Take a user-supplied MP4 **as the motion/structure source** and regenerate a PS2-styled clip that follows that footage (not text-only I2V).

## Kaggle session strategy (avoid limits)

Kaggle allows only **2 concurrent batch GPU sessions**. Restarting SaveAndRunAll per segment burns sessions and queues.

**Do this instead:**

1. **One** SaveAndRunAll for the whole clip  
2. Notebook loads `WanVACEPipeline` **once**  
3. Loops segments s01→s04 with CUDA cache clear between  
4. **Checkpoints** `v2v_sXX.mp4` + `v2v_report.json` after each segment  
5. `ffmpeg` concat → `v2v_full.mp4`  
6. Prefer **49f @ 12fps / 12 steps** so four segments fit one session wall-time  

Do **not** launch a second kernel while this run is active.

## Input locations

| Path | Role |
|---|---|
| `/opt/cursor/artifacts/control_source.mp4` | Full user upload (~17.2s) on Cloud Agent |
| `/opt/cursor/artifacts/control_source_s0N.mp4` | v27: eight ~2.15s segments (was four ~4.29s) |
| `ps2-pipeline/kaggle/artifacts/control_source_manifest.json` | Segment index |
| `ps2-pipeline/kaggle/artifacts/control_source_s0N_frames.zip` | ~32 JPG frames / segment (git-friendly; `*.mp4` ignored) |

## Method (Kaggle T4) — rigid pins (v27)

Notebook: [`kaggle/ps2_v2v_source_control.ipynb`](../kaggle/ps2_v2v_source_control.ipynb)

1. Download manifest + frame zips + `id_pack.zip` (+ `lock_schedule.json`)  
2. Per frame: **lock** → scene-matched PS2 RGB + mask `0` · **free** → Depth-Anything RGB + mask `255`  
3. Prefer **25f @ 12fps**; locks at start/mid/last (skip NSFW mid/last)  
4. Compact `reference_images` (≤3 ID views)  
5. Bridge: previous last frame → next `video[0]` + black mask  
6. Soft `xfade` concat (~0.3s)  
7. Builder: [`scripts/build_rigid_pins_bundle.py`](../scripts/build_rigid_pins_bundle.py)

Why (v18/v20 failed with soft refs only): [`anchoring-first-principles.md`](anchoring-first-principles.md)  
Identity pack / schema: [`identity-feedin.md`](identity-feedin.md)

## Limits

- Fun Control 14B / Animate need more VRAM; 1.3B VACE is the T4 path.  
- “Exact” means **same camera/subjects/timing via control**, not a pixel copy.  
- Soft subject masks alone are insufficient — use black-mask keyframe locks.
