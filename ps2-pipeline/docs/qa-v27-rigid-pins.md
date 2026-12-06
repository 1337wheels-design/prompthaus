# Full QA — v27 rigid pins V2V

Stand: 2026-12-06 (Europe/Vienna ~23:35)  
Kaggle: `ps2-i2v-first-frame` **v27** · phase `v2v_rigid_pins`  
Artifact: `/opt/cursor/artifacts/v2v_full_v27.mp4` (~14.6 s after xfade, 2.05 MB)  
Baseline: `/opt/cursor/artifacts/v2v_full_v26.mp4` (depth + 4×4s keyframe locks)

## Run facts

| Seg | locks | infer_s | status |
|---|---|---|---|
| s01 | [0, 12] | 532.4 | ok |
| s02 | [0] | 527.9 | ok |
| s03 | [0] | 528.4 | ok |
| s04 | [0, 12] | 528.3 | ok |
| s05 | [0] | 527.6 | ok |
| s06 | [0, 12, 24] | 528.4 | ok |
| s07 | [0] | 528.5 | ok |
| s08 | [0, 24] | 527.6 | ok |

Config: 832×480 · **25f** · 12 fps · 12 steps · concat **xfade 0.3s**  
Conditioning: `rigid_pins+depth_free+compact_refs` · status **ok**  
NSFW/passenger mid/last RGB pins skipped (so several segs only bridge-lock).

## Scores (1–5) — videoReview head-to-head

| Axis | v27 | v26 (this review) | Note |
|---|---|---|---|
| Cabin / scene rigidity | **3** | 2 | Better; still melts ~4–5s, ~9s, ~13s |
| Sheet-flash / ID backdrop | **4** | 2 | Grey sheet flashes largely gone |
| Seams | **3** | 2 | Soft xfade helps; hard smear remains |
| Identity | **3** | 2 | Jacket/silhouette better; face still drifts |
| Dark-segment stability | **3** | 2 | No v26-style near-black collapse |
| **Overall** | **3** | **2** | Clear step up; not warp-free |

Prior standalone v26 QA had labeled overall **3/5**; this paired review is harsher on v26. Either way v27 wins the head-to-head and keeps the ≥3 bar.

## What worked

- Scene-matched locks removed ID-sheet flashes  
- Shorter clips + xfade improved seam readability  
- Dark segments stay legible vs v26 mud  
- Full 8-seg SaveAndRunAll completed (~75 min GPU)

## What remains

- Mid-clip warp/melt still present (esp. ~4–5s, ~9s, ~13s)  
- Many NSFW windows only got `[0]` pins → free windows still long there  
- Face identity still needs mesh-rendered locks  

## Next levers

1. **Cabin-ROI black masks** on free/NSFW frames (lock dash/seats without locking screen RGB)  
2. Recover mid/last pins in NSFW segs via screen-scrubbed scene locks  
3. Meshy/InstantMesh hero locks for identity  
4. Optional stronger `conditioning_scale` once locks are clean

See: `docs/qa-v27-rigid-pins-plan.md`, `docs/qa-v26-depth-keyframe.md`
