# v27 experiment plan — rigid pins

Stand: 2026-12-06 (Europe/Vienna)  
Branch: `cursor/ps2-rigid-pins-7695`  
Kaggle target: `coachfrank/ps2-i2v-first-frame` next SaveAndRunAll after push

## Hypothesis

v26 warping comes from **too few black-mask pins over ~4s free windows**, plus **ID-sheet mid-locks** fighting the cabin. Shorter segments + scene-matched locks → more rigid geometry.

## Changes vs v26

| Lever | v26 | v27 |
|---|---|---|
| Segments | 4 × ~4.29s | **8 × ~2.15s** |
| Gen length | 49f @ 12fps | **25f @ 12fps** (~2.08s) |
| Lock indices | `[0, 24]` | **`[0, 12, 24]`** (start/mid/last) |
| Mid/last RGB | ID-pack sheets | **Scene-matched PS2** of source frame |
| NSFW / passenger times | still sheet-locked | **skip mid/last RGB** (depth-only) |
| Concat | hard `-c copy` | **`xfade` ~0.3s** |
| Free frames | Depth-Anything | unchanged |

## Expected GPU

~8 × (25/49) of v26 segment time ≈ similar total wall (~70–90 min). Quota OK.

## Success criteria

| Axis | Target vs v26 |
|---|---|
| Warp / rubber geometry | Clearly reduced |
| Cabin rigidity | ≥ v26 grounding, fewer melts |
| Sheet flashes | Gone |
| Seams | Soft; no hard reset |
| Overall | ≥ 3/5, ideally 4 on rigidity |

## Artifacts

- Builder: `scripts/build_rigid_pins_bundle.py`
- Manifest / schedule / zips / `id_pack.zip` under `kaggle/artifacts/`
- Notebook: `kaggle/ps2_v2v_source_control.ipynb` (`BRANCH=cursor/ps2-rigid-pins-7695`)
