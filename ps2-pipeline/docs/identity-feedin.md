# Identity feed-in (core video elements)

Stand: 2026-12-06 (Europe/Vienna)

## Goal

Feed **identity, motion, ROI, style, and timing** as separate channels — not one prompt — into the Kaggle V2V path.

## Bundle

```text
input/bundle/control_source/
  id/{front,three_quarter,side,jacket}.jpg
  hero/s0N_start.jpg
  masks/s0N_subject.png
  style/ps2_anchor.jpg
  manifest.json
input/figur_a_sheet.png          # 2×2 sheet (also character.reference_image)
kaggle/artifacts/id_pack.zip     # id + hero + masks for notebook download
```

## Model slots (WanVACE 1.3B @ T4)

| Element | Feed |
|---|---|
| Motion / camera | Canny control video → `video=` |
| Identity / outfit | ID pack (+ per-seg hero) → `reference_images=` |
| ROI | Subject masks → `mask=` (white=generate) |
| Cross-seg bridge | Previous segment last frame → extra `reference_images` entry |
| Style | Baked into ID/hero + short PS2 prompt/neg |
| Timing | Manifest segments; one-session loop; ffmpeg concat |

## Schema

`scenes.json` now supports:

- `character.reference_images[]`
- per scene: `hero_still`, `control_video`, `subject_mask`

## Notebook

[`kaggle/ps2_v2v_source_control.ipynb`](../kaggle/ps2_v2v_source_control.ipynb) on branch `cursor/ps2-identity-feedin-7695`.
