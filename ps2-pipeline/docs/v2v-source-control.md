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
| `/opt/cursor/artifacts/control_source_s0N.mp4` | Equal ~4.29s segments |
| `ps2-pipeline/kaggle/artifacts/control_source_manifest.json` | Segment index |
| `ps2-pipeline/kaggle/artifacts/control_source_s0N_frames.zip` | 65 JPG frames / segment (git-friendly; `*.mp4` ignored) |

## Method (Kaggle T4) — keyframe lock

Notebook: [`kaggle/ps2_v2v_source_control.ipynb`](../kaggle/ps2_v2v_source_control.ipynb)

1. Download manifest + frame zips + `id_pack.zip` (+ `lock_schedule.json`)  
2. Per frame: **lock** → PS2 RGB + mask `0` · **free** → Canny + mask `255`  
3. Compact `reference_images` (≤3 ID views)  
4. Bridge: previous last frame → next `video[0]` + black mask (pixel lock)  
5. Sequential CPU offload; OOM ladder shared after first success  
6. Concat all segment MP4s  

Why (v18/v20 failed with soft refs only): [`anchoring-first-principles.md`](anchoring-first-principles.md)  
Identity pack / schema: [`identity-feedin.md`](identity-feedin.md)

## Limits

- Fun Control 14B / Animate need more VRAM; 1.3B VACE is the T4 path.  
- “Exact” means **same camera/subjects/timing via control**, not a pixel copy.  
- Soft subject masks alone are insufficient — use black-mask keyframe locks.
