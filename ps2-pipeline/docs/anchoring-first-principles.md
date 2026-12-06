# Anchoring from first principles (post v18/v20 audit)

Stand: 2026-12-06 (Europe/Vienna)

## Verdict

**Soft identity refs do not anchor.** v18 (ID pack + subject masks + last-frame-as-ref) and v20 (+ 1fps clean anchors in `reference_images`) both scored **overall 2/5**. Same failure mode: hard identity/perspective resets at ~4 / 8 / 12 s, morphs, screen/vent hallucinations.

## What the pipeline was doing (broken recipe)

| Slot | v18 / v20 | Effect |
|---|---|---|
| `video=` | Canny edges only | No RGB appearance to preserve |
| `mask=` | Soft subject ROI, **mean ≈ 240/255 (~94% white)** | Almost full regenerate |
| `reference_images=` | 5–7 soft ID / anchor / prev_last frames | Weak guidance; competes with itself |
| Bridge | prev last frame **only as another ref** | Seams still free to invent |
| Concat | Hard `ffmpeg -c copy` cut | Seams visible even if near-match |

WanVACE semantics (diffusers `WanVACEPipeline`):

- **mask black (0)** → keep / condition from the corresponding `video` frame  
- **mask white (255)** → generate  
- **`reference_images`** → soft identity latents, **not** pixel locks  

Feeding Canny + white masks makes black-mask regions meaningless for identity (you would only “keep” edges). Extra refs cannot compensate.

## Source hazards (unchanged)

- NSFW infotainment frames: a02–a06, a09–a11 → motion-only (Canny), never RGB lock  
- Other passengers: a14–a16 → never hero ID  
- Clean driver moments: a01, a08, a13 → inform **which ID-pack view** to lock, not photoreal RGB (photoreal lock would leak camera-phone look)

## First-principles recipe (v21+)

### 1. Pixel locks, not soft refs

At lock indices, put **PS2 RGB** into `video[i]` and **full black** into `mask[i]`.

| Lock | Content |
|---|---|
| Segment frame 0 | s01: hero still · s02+: **previous segment last generated frame** |
| Mid (~frame 24/49) | Compact ID-pack view matching segment `primary_id_view` |
| Optional last | Soft; prefer relying on next seg’s frame-0 bridge |

Photoreal 1fps anchors stay classification + motion only. They **select** which PS2 view to lock; they are not the locked RGB.

### 2. Free frames stay generative

Non-lock indices: Canny from scrubbed source → `video[i]`, white `mask[i]`. Motion without forcing appearance.

### 3. Compact references

`reference_images` ≤ 3 (e.g. front, three_quarter, jacket). Do not dump 7 competing images.

### 4. Bridge is a mask lock, not a ref

`prev_last` → `video[0]` + black mask on the next segment. That is the only reliable seam fix on T4 VACE 1.3B.

### 5. Session shape (keep)

One SaveAndRunAll, model once, checkpoint per segment, then concat. Do not burn the 2-session GPU cap.

## Files

| Path | Role |
|---|---|
| `kaggle/artifacts/lock_schedule.json` | Per-segment lock indices + lock asset ids |
| `kaggle/ps2_v2v_source_control.ipynb` | Keyframe-lock prep + generate |
| `docs/qa-v20-1fps.md` | v20 QA record |
| `docs/qa-identity-v2v.md` | v18 QA record |

## Success criteria (next run)

| Axis | Target |
|---|---|
| Seam at 4/8/12 s | No hard identity reset (frame-0 pixel bridge) |
| Identity | Same face/jacket language across segs (ID mid-locks) |
| NSFW bleed | None (no dash RGB locks) |
| Overall QA | ≥ 3/5 before further style tuning |

## v24 result (2026-12-06 ~17:20 Vienna)

Kaggle v24 COMPLETE · phase `v2v_keyframe_lock` · all 4 segs ok · locks `[0,24]` · **overall still 2/5**.

- Seams at ~4/8/12 s **not fixed** despite black-mask bridges  
- New failure: **Canny wireframe bleed** into output (~2–3 s)  
- Jacket color holds; face/hair still drift  
- Full write-up: `docs/qa-v24-keyframe-lock.md`
