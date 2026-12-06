# Full QA — v20 1fps-anchored V2V

Stand: 2026-12-06 (Europe/Vienna ~12:33)  
Kaggle: `ps2-i2v-first-frame` v20 · phase `v2v_identity_feedin_1fps_anchors`  
Artifact: `/opt/cursor/artifacts/v2v_full.mp4` (~16.3 s, 1.8 MB)

## Run facts

| Seg | refs | anchor_id_refs | infer_s | status |
|---|---|---|---|---|
| s01 | 6 | a01 | 1349 | ok |
| s02 | 7 | a08 | 1472 | ok |
| s03 | 7 | a08 | 1471 | ok |
| s04 | 7 | a13 | 1469 | ok |

Config: 832×480 · 49 frames · 12 fps · 12 steps · sequential CPU offload  
Wall: started 10:52 → finished 12:31 Vienna (~99 min GPU)

## Scores (1–5)

| Axis | Score | Note |
|---|---|---|
| Motion | 2 | Erratic / tumbling; not handheld in-car |
| Identity | 2 | Resets at seams; morphs mid-seg |
| Style (PS2) | 2 | Occasional low-poly; mostly melt |
| Temporal continuity | 2 | Hard seams ~4 / 8 / 11 s |
| **Overall** | **2** | Same class as v18 — anchors-as-refs insufficient |

## Failure highlights

- ~4 s — perspective + identity jump  
- ~7–8 s — second face from driver head  
- ~8–11 s — red horizontal “screen/vent” glitch over face  
- ~11–16 s — rear-head / jacket mush, wild pan  

## Conclusion

Adding clean 1fps frames to `reference_images` did **not** fix anchoring. Proceed with **keyframe lock** (black-mask RGB at boundaries) — see `anchoring-first-principles.md`.
