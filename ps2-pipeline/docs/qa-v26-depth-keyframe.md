# Full QA — v26 depth + keyframe-lock V2V

Stand: 2026-12-06 (Europe/Vienna ~19:32)  
Kaggle: `ps2-i2v-first-frame` **v26** · phase `v2v_depth_keyframe_lock`  
Artifact: `/opt/cursor/artifacts/v2v_full.mp4` (~16.3 s, 1.7 MB)  
Baseline: `/opt/cursor/artifacts/v2v_full_v24.mp4` (Canny free frames · overall **2/5**)

## Run facts

| Seg | locks | refs | infer_s | status | bytes |
|---|---|---|---|---|---|
| s01 | [0, 24] | 3 | 1046.4 | ok | 425409 |
| s02 | [0, 24] | 3 | 1045.1 | ok | 506508 |
| s03 | [0, 24] | 3 | 1047.3 | ok | 211532 |
| s04 | [0, 24] | 3 | 1045.6 | ok | 517436 |

Config: 832×480 · 49f · 12 fps · 12 steps · Depth-Anything V2 Small precompute **40.1 s**  
Wall: started 18:12 → finished 19:25 Vienna (~73 min GPU)  
Conditioning: `keyframe_lock+depth_free+compact_refs` · status **ok**

## Scores (1–5) — videoReview vs v24

| Axis | v26 | v24 | Note |
|---|---|---|---|
| Cabin / scene grounding | **4** | 1 | Stays in car; no exterior SUV invent |
| Wireframe / Canny bleed | **5** | 1 | Bleed gone |
| Identity | 1.5 | 2 | Still weak; mid-lock sheet flashes hurt |
| Seams ~4 / 8 / 12 s | **4** | 2 | Bridges much cleaner |
| s03 stability | 1.5 | 2 | Near-black collapse ~8.4–11.2 s |
| **Overall** | **3** | **2** | First ≥3/5 run |

## What worked

- Depth free frames → coherent dash / seats / wheel / windows  
- No Canny wireframe bleed  
- `prev_last` seams improved (esp. ~8 s MAD collapse fixed)

## What remains

- Mid-lock RGB stills flash as grey-backdrop character sheets (shared with v24)  
- s03 blackout (source near-plane / dark lock compounding)  
- Face identity still drifts (hero mesh locks still needed)

## Next levers

1. Scene-matched mid-locks (or mesh-rendered locks) — stop sheet flashes  
2. s03 depth/luma audit + clamp near-plane  
3. Meshy/InstantMesh hero for identity (track 1)

See: `docs/scalable-asset-factory.md`, `docs/qa-v24-keyframe-lock.md`
