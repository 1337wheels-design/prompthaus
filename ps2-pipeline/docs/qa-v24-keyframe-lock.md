# Full QA — v24 keyframe-lock V2V

Stand: 2026-12-06 (Europe/Vienna ~17:20)  
Kaggle: `ps2-i2v-first-frame` v24 · phase `v2v_keyframe_lock`  
Artifact: `/opt/cursor/artifacts/v2v_full.mp4` (~16.3 s, 2.1 MB)  
Baseline: `/opt/cursor/artifacts/v2v_full_v20.mp4` (prior overall **2/5**)

## Run facts

| Seg | locks | refs | infer_s | status | bytes |
|---|---|---|---|---|---|
| s01 | [0, 24] | 3 | 985.2 | ok | 467856 |
| s02 | [0, 24] | 3 | 985.1 | ok | 435873 |
| s03 | [0, 24] | 3 | 983.5 | ok | 635160 |
| s04 | [0, 24] | 3 | 983.8 | ok | 559421 |

Config: 832×480 · 49 frames · 12 fps · 12 steps · sequential CPU offload · ≤3 refs  
Wall: started 16:08 → finished 17:17 Vienna (~69 min GPU after queue clear)  
Conditioning: `keyframe_lock+canny_free+compact_refs` · status **ok**

## Scores (1–5) — videoReview vs v20

| Axis | v24 | v20 | Note |
|---|---|---|---|
| Motion / continuity | 2 | 2 | Hard seams still at ~4 / 8 / 12 s |
| Identity | 2 | 2 | Face/hair reset across segs; jacket color holds |
| Style (PS2) | 2 | 2 | Brief low-poly hits; Canny wireframe + smears |
| Artifact / bleed | 2 | 2 | Severe Canny dash bleed ~2–3 s (new failure mode) |
| **Overall** | **2** | **2** | No meaningful net gain over soft-ref baseline |

## Failure highlights (v24)

- ~0–1 s — blurry/painterly driver start  
- ~2–3 s — **raw white-on-black Canny dashboard outlines** leak into output  
- ~4 s — hard cut to boxed vent/interior geometry (seam)  
- ~7–8 s — jump to exterior / door / SUV-window view (seam + identity)  
- ~11 s — mangled hand; face morph  
- ~12–14 s — daylight reset + unrelated clean profile  

NSFW: none detected. Passenger: no clear second face (indistinct silhouette ~5 s).

## Conclusion

Black-mask keyframe locks + prev_last bridge **ran successfully** but did **not** fix seams or identity on WanVACE 1.3B T4. New regression: Canny control frames bleeding into the rendered look.

Likely next levers (pick after accept/discard):

1. Stronger lock density / longer black-mask hold around bridges  
2. Replace free-frame Canny with softer edges or RGB-low conditioning (stop wireframe leak)  
3. Hero **mesh → rendered locks** instead of still ID pack (video→3D research track)  
4. Soft crossfade / overlap blend at concat instead of hard `-c copy`  

See also: `anchoring-first-principles.md`, research suggestions (motion-scored keyframes + mesh ID pack).
