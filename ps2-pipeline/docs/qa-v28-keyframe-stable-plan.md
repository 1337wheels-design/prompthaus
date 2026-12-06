# v28 — keyframe-stable PS2 (recover look, cut shake)

Stand: 2026-12-06 (Europe/Vienna)  
Branch: `cursor/ps2-keyframe-stable-7695`

## What went wrong in v27

Scene-matched **phone posterize** locks → Wan followed photoreal cabin texture. PS2 look collapsed even though warp improved.

## Fix

1. **Low-similarity safe anchors** (no NSFW): `a00, a01, a07, a12, a13, a15`  
   - pre-flip: a00/a01/a07 · post-flip: a12/a13/a15 (~11s)
2. **Strong PS2 locks** — remap scrubbed keyframes onto `style/ps2_anchor` + ID palette (not phone posterize)
3. **KF→KF only** — 5 short transitions, locks at start / hold / end; depth on free frames; soft xfade
4. **Cast catalog** — 5 seats + cabin proxy + console phone prop (`assets/catalog.json`)

## Scene truth

Full car, 5 people (2 front / 3 back). Camera from middle back. Console iPhone plays video (never RGB-lock that plate). Recording camera flips once.

## Artifacts

| Path | Role |
|---|---|
| `scripts/pick_low_sim_anchors.py` | Anchor picker |
| `scripts/build_keyframe_stable_bundle.py` | Bundle + PS2 locks + preview |
| `keyframe_composition.json` | Selected beats |
| `/opt/cursor/artifacts/v28_keyframes_ps2_preview.mp4` | Stills crossfade (no GPU) |
| `kaggle/ps2_v2v_source_control.ipynb` | v28 SaveAndRunAll |

## Success criteria

| Axis | Target |
|---|---|
| PS2 look | Clearly stronger than v27 |
| Motion | Stabilized; no full handheld restyle |
| NSFW | None in RGB locks |
| Overall | ≥ 3/5 with style recovered |
