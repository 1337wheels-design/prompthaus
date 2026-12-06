# Full QA — v28 keyframe-stable V2V

Stand: 2026-12-07 (Europe/Vienna ~00:45)  
Kaggle: `ps2-i2v-first-frame` **v29** (notebook label v28 phase) · phase `v2v_keyframe_stable`  
Artifact: `/opt/cursor/artifacts/v2v_full_v28.mp4` (~6.1 s after xfade, 873 KB)  
Baseline: `/opt/cursor/artifacts/v2v_full_v27.mp4` · style target: `v28_keyframes_ps2_preview.mp4`

## Run facts

| Seg | KF | locks | infer_s | status |
|---|---|---|---|---|
| s01 | a00→a01 | [0, 5, 16] | 361.8 | ok |
| s02 | a01→a07 | [0, 5, 16] | 360.0 | ok |
| s03 | a07→a12 | [0, 5, 16] | 359.7 | ok |
| s04 | a12→a13 | [0, 5, 16] | 359.0 | ok |
| s05 | a13→a15 | [0, 5, 16] | 359.4 | ok |

Config: 832×480 · **17f** · 12 fps · 12 steps · concat **xfade 0.25s**  
Conditioning: `ps2_keyframe_stable+depth_free+compact_refs` · status **ok**  
Wall ~34.5 min GPU (started ~00:02 Vienna / finished ~00:35 Vienna).

## Scores (1–5) — videoReview head-to-head

| Axis | v28 | v27 | Note |
|---|---|---|---|
| PS2 look | **3** | 2 | Endpoints more chunky/quantized; mid morph washes it |
| Rigidity / stability | **2** | 3 | Short KF gaps still smear/melt hard |
| Identity | **2** | 2 | Young→older driver swap ~00:04–00:05 |
| NSFW absence | **3** | 3 | No explicit console plate; risky smudges in v27 only |
| Cabin structure | **2** | 3 | v28 loses cabin mid-transition |
| **Overall** | **2** | **3** | Style recovered partially; structure regresses |

## What worked

- Style-palette locks beat phone-posterize at keyframe endpoints (PS2_look 3 > 2)  
- NSFW screen RGB never locked  
- Full 5-seg SaveAndRunAll completed cleanly (~6 min/seg)  
- Preview stills prove the target look exists; Wan just doesn't hold it through free frames

## What remains / failed

- `00:01` full-frame smear; `00:02–00:03` cabin→exterior melt + flash  
- Identity flip at `00:04–00:05` (not one driver)  
- Overall **below** v27 — KF→KF alone without mesh/cabin anchors is not enough  
- Preview stills remain clearly stronger PS2 than generated motion

## Next levers

1. **Hold-heavy** segments: mostly black-mask PS2 stills + tiny generative window (or stills crossfade + micro I2V)  
2. Keep **v27 cabin grounding** + apply PS2 quantization as consistent post / lock style, not sparse KF alone  
3. **Meshy/InstantMesh** cabin+driver locks once `MESHY_API_KEY` present  
4. Single identity ref enforced across all KF locks (no a00/a15 age drift)

See: `docs/qa-v28-keyframe-stable-plan.md`, `docs/qa-v27-rigid-pins.md`
