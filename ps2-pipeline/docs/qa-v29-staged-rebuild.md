# Full QA — v29 staged rebuild (hold-heavy skit)

Stand: 2026-12-08 (Europe/Vienna ~03:35)  
Kaggle: `ps2-i2v-first-frame` **v31** · phase `v2v_staged_rebuild`  
Artifact: `/opt/cursor/artifacts/v2v_full_v29.mp4` (~9.1 s, 366 KB)  
Baseline: `/opt/cursor/artifacts/v2v_full_v28.mp4` · target: `v29_staged_holds_preview.mp4`

## Run facts

| Seg | shot | locks | infer_s | status |
|---|---|---|---|---|
| s01 | k00_grab | 16 | 340.9 | ok |
| s02 | k02_driver | 16 | 341.6 | ok |
| s03 | k04_rear_shock | 16 | 341.0 | ok |
| s04 | k05_midback_pov | 16 | 340.9 | ok |
| s05 | k07_rear_cu | 16 | 341.2 | ok |
| s06 | k09_driver_profile | 16 | 340.4 | ok |
| s07 | k11_ots_glare | 16 | 340.6 | ok |

Config: 832×480 · **17f** · 12 fps · **10 steps** · concat **xfade 0.15s**  
Conditioning: `hold_heavy_ps2+micro_free` · status **ok**

## Scores (1–5) — videoReview head-to-head

| Axis | v29 | v28 | Note |
|---|---|---|---|
| PS2 look | **3** | 2 | Holds keep quantized skit look |
| Rigidity / stability | **3** | 2 | No v28 melt/morph collapse |
| Identity | **3** | 2 | Per-shot cast stable |
| NSFW absence | **3** | 3 | Clean |
| Shot / cabin structure | **3** | 2 | Shot grammar preserved |
| **Overall** | **3** | **2** | Meets ≥3 bar |

## What worked

- Hold-heavy (16/17 black-mask) stops KF→KF morph failure from v28  
- Skit shot list reproduces preview order/framing  
- All 7 segments completed (~341s each)

## What remains

- Soft xfade ghosting ~00:06 (passenger↔driver)  
- Baked subtitles quantized / hard to read  
- Holds nearly static — need micro mouth/head motion before InstantMesh

## Next levers

1. Hard cuts (or shorter/no xfade) between shots  
2. Strip/recomposite subtitles after PS2 pass  
3. InstantMesh heroes from `assets/instantmesh_queue.json`  
4. Optional micro I2V only inside a hold

See: `docs/qa-v29-staged-rebuild-plan.md`, `docs/qa-v28-keyframe-stable.md`
