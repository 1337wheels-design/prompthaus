# V2V source control (exact user clip → PS2 restyle)

Stand: 2026-12-05

## Intent

Take a user-supplied MP4 **as the motion/structure source** and regenerate a PS2-styled clip that follows that footage (not text-only I2V).

## Input locations

| Path | Role |
|---|---|
| `/opt/cursor/artifacts/control_source.mp4` | Full user upload (~17s) on Cloud Agent |
| `/opt/cursor/artifacts/control_source_s01.mp4` | First ~4.06s segment, 480×832 |
| `ps2-pipeline/kaggle/artifacts/control_source_s01_frames.zip` | 65 JPG frames @ 16fps (git-friendly; `*.mp4` ignored) |
| `ps2-pipeline/kaggle/artifacts/control_source_s01_f00.jpg` | First-frame still |

## Method (Kaggle T4)

Notebook: [`kaggle/ps2_v2v_source_control.ipynb`](../kaggle/ps2_v2v_source_control.ipynb)

1. Download frame zip from this branch  
2. Build **Canny** control video (structure of the exact segment)  
3. `WanVACEPipeline` (`Wan-AI/Wan2.1-VACE-1.3B-diffusers`) with white masks (full restyle)  
4. Sequential CPU offload + OOM ladder 65→49→33 frames  

## Limits

- Local CLI (`scenes.json`) still has **no** `control_video` field — V2V is Kaggle-first.  
- Full 17s needs multiple segments + concat (s01 is the first beat).  
- Fun Control 14B / Animate are stronger but usually need ≥24GB; 1.3B VACE is the T4 path.  
- “Exact” means **same camera/subjects/timing via control**, not a pixel copy.
