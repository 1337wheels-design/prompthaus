# Identity feed-in → keyframe lock

Stand: 2026-12-06 (Europe/Vienna)

## Goal

Feed **identity, motion, ROI, style, and timing** as separate channels — not one prompt — into the Kaggle V2V path.

**v18/v20 lesson:** soft `reference_images` + nearly-white masks do **not** anchor identity. See [`anchoring-first-principles.md`](anchoring-first-principles.md).

## Bundle

```text
input/bundle/control_source/
  id/{front,three_quarter,side,jacket}.jpg
  hero/s0N_start.jpg
  locks/s0N_{f00,mid}.jpg     # PS2 RGB lock plates
  lock_schedule.json
  masks/s0N_subject.png       # legacy soft ROI (deprecated for v21+)
  style/ps2_anchor.jpg
  anchors_1fps/               # classify only; NSFW/passenger never RGB-lock
  manifest.json
kaggle/artifacts/id_pack.zip  # id + hero + locks + schedule for notebook
kaggle/artifacts/lock_schedule.json
```

## Model slots (WanVACE 1.3B @ T4) — v21+

| Element | Feed |
|---|---|
| Motion / camera | Canny on **free** frames → `video=` |
| Hard identity | PS2 RGB lock plates → `video[i]` + **mask 0** |
| Soft identity | ≤3 ID pack views → `reference_images=` |
| Cross-seg bridge | `prev_last` → next `video[0]` + **mask 0** |
| Style | Baked into lock plates + short PS2 prompt/neg |
| Timing | Manifest segments; one-session loop; ffmpeg concat |

### Do not

- Put photoreal NSFW dash frames or passenger faces into RGB locks  
- Use all-white / ~94%-white soft masks as the only “ROI”  
- Rely on 5–7 competing `reference_images` without pixel locks  

## Schema

`scenes.json` supports:

- `character.reference_images[]`
- per scene: `hero_still`, `control_video`, `subject_mask`

Lock schedule lives in `lock_schedule.json` (Kaggle path of record).

## Notebook

[`kaggle/ps2_v2v_source_control.ipynb`](../kaggle/ps2_v2v_source_control.ipynb) on branch `cursor/ps2-keyframe-lock-7695` · phase `v2v_keyframe_lock`.

## QA history

- v18 identity-feedin: [`qa-identity-v2v.md`](qa-identity-v2v.md) → 2/5  
- v20 1fps soft anchors: [`qa-v20-1fps.md`](qa-v20-1fps.md) → 2/5  
