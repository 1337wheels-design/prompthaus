# Full QA — identity-feedin V2V (`v2v_full.mp4`)

Stand: 2026-12-06 (Europe/Vienna ~10:05)  
Artifacts: `/opt/cursor/artifacts/v2v_full.mp4`, strips in `/opt/cursor/artifacts/qa_identity_v2v/`

## Scores (1–5)

| Axis | Score | Note |
|---|---|---|
| Motion | 2 | Shake present but framing/POV invents new angles vs source |
| Identity | 2 | Red jacket recurs; face/body reset each segment |
| Style (PS2) | 2 | Brief low-poly hints; mostly AI melt/smear |
| Temporal continuity | 2 | Hard resets at ~4 / 8 / 12 s |
| **Overall** | **2** | Technically complete; not usable as exact restyle |

## Source vs output (1 fps)

Contact strips:

- Control: `kaggle/artifacts/control_1fps_strip.jpg` (a00–a16)
- V2V: `kaggle/artifacts/v2v_1fps_strip.jpg` (v00–v15)

Source beats: backseat → dash/road → wheel → driver profile → dash again → other passengers.  
V2V beats: floating/detached heads on dash, bald red-jacket figure, vent-cropped face, behind-head / melt — **not** the same shot list.

## Seams

| Time | Failure |
|---|---|
| ~4 s | Perspective + identity reset |
| ~8 s | Extreme facial crop / lighting jump |
| ~12 s | Spatial collapse; jacket-dominated mush |

## Source hazards for next build

1 fps audit of `control_source.mp4` shows **NSFW content on the car infotainment screen** in multiple seconds (≈t02–t06, t09–t11). Those anchors are **motion-only** (canny), never identity RGB refs. Passenger faces at t14–t16 are **not** the hero — do not feed as ID.

Clean identity-ish source moments: **t01, t08, t13** (driver profile / red jacket).

## Next build: 1 fps anchors

Pack: `input/bundle/control_source/anchors_1fps/` + `kaggle/artifacts/anchors_1fps.zip`  
Manifest: `anchors_1fps_manifest.json` (roles, `usable_as_id_ref`, NSFW flags)

Plan:

1. Keep Canny motion from all frames  
2. `reference_images` = PS2 ID pack + only `usable_as_id_ref` anchors in the segment window  
3. At each integer second / segment boundary, inject the nearest clean anchor  
4. Scrubbed RGB copies under `anchors_1fps_scrubbed/` if a dash frame must be used for camera lock  
5. Prefer keyframe/inpaint (black mask on locked RGB keyframes) over white-mask full regenerate if T4 allows  

See also: `docs/identity-feedin.md`
