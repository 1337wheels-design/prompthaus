# Scalable PS2 pipeline — Meshy-style asset factory + depth VACE

Stand: 2026-12-06 (Europe/Vienna)  
Branch: `cursor/ps2-asset-factory-7695`  
Decision: **Accept (1) hero mesh locks + (2) depth control**; learn Meshy game-dev patterns; **do not** full-remodel cabin from phone video.

## Goal

One **repeatable, scalable** path:

> concept stills → game-ready hero mesh → rendered lock pack → depth-conditioned V2V → QA → more scenes/clips without reinventing identity

v24 proved black-mask locks with still ID pack + Canny free frames = **2/5** (seams + Canny bleed). This design fixes the **identity source** (mesh) and the **motion control** (depth).

## What Meshy game creators do (steal these, not the whole product)

Indie Meshy → Unity pipelines ([Jlemarchand / Meshy blog](https://www.meshy.ai/blog/point-and-click-game), [Game assets guide](https://docs.meshy.ai/en/webapp/guides/use-cases/game-assets)):

| Pattern | Their use | Our use |
|---|---|---|
| Strong 2D first | Krita + ControlNet T-pose; iterate before 3D | PS2 concept stills (already have ID pack) |
| **Unlighting** | Strip shadows/highlights so 2D→3D reads shape not lighting | Preprocess ID stills before Image→3D |
| Image→3D + symmetry | Meshy Image to 3D, check face/hands/joints | Hero mesh once; reuse across all clips |
| Poly budget | Remesh to platform budget (mobile 3–5k, PC 20–50k) | Target **PS2-ish 2–8k** faces |
| Style texture | Meshy N1 for stylized / few seams | Bake flat PS2 palette (no PBR gloss) |
| Blender cleanup | Origin, decimate, UV fix ([Meshy→Blender](https://help.meshy.ai/en/articles/16100257-meshy-to-blender-cleanup-workflow)) | Render lock cameras + optional EEVEE previz |
| Asset catalog | 3D Agent for style-consistent sets | `assets/` registry: hero, jacket, cabin_proxy |
| API scale | [`POST /openapi/v2/image-to-3d`](https://docs.meshy.ai/api/v2/image-to-3d.md) `meshy-t2.5` + `meshy-n1` | Secret `MESHY_API_KEY`; fallback InstantMesh on Kaggle |

**Do not copy:** Meshy “3D → video” as the only generator. We keep WanVACE (or later depth-VACE) for **camera-matched** restyle of the real clip. Meshy/Blender own **identity geometry**; video models own **motion + style fill**.

## Target architecture (scalable)

```
┌─────────────┐   unlight + PS2 stills    ┌──────────────────┐
│ Concept ID  │ ─────────────────────────▶│ Image→3D (Meshy  │
│ pack / gen  │                           │ T2.5 or Instant) │
└─────────────┘                           └────────┬─────────┘
                                                   │ GLB
                                                   ▼
┌─────────────┐   lock cameras + bake     ┌──────────────────┐
│ Blender     │◀──────────────────────────│ Hero asset       │
│ (optional   │   front / ¾ / side /       │ (poly-budgeted)  │
│  MCP later) │   jacket / seated         └──────────────────┘
└──────┬──────┘
       │ lock RGB + optional depth of hero
       ▼
┌─────────────┐   Video Depth Anything    ┌──────────────────┐
│ Source clip │ ─────────────────────────▶│ Depth sequence   │
│ scrubbed    │                           │ (free frames)    │
└──────┬──────┘                           └────────┬─────────┘
       │                                           │
       │  black-mask RGB locks @ 0 + mid + bridge  │
       ▼                                           ▼
┌─────────────────────────────────────────────────────────────┐
│ WanVACE (T4): video=locks∪depth , mask=black∪white , refs≤3 │
│ One SaveAndRunAll · segment checkpoints · soft seam optional│
└─────────────────────────────────────────────────────────────┘
```

### Layers (scale independently)

| Layer | Artifact | Scales by |
|---|---|---|
| **A — Identity** | `assets/heroes/<id>/model.glb` + `locks/*.jpg` | New character = new Meshy job |
| **B — Control** | `depth/<clip>/<seg>/*.png` | New clip = re-run depth only |
| **C — Schedule** | `lock_schedule.json` | Same hero, new timings |
| **D — Generate** | Kaggle notebook / cloud GPU | Parallel clips if quota allows |
| **E — QA** | videoReview checklist | Automated gate before next spend |

Cabin: optional **blockout proxy** (Meshy prop or Blender cubes), not photogrammetry of the phone cabin.

## Implementation phases

### Phase 0 — Secrets & contract (this PR)

- Bind `MESHY_API_KEY` (user fills in Cursor Secrets; never paste in chat)
- Schema: `assets/catalog.json` (hero id, poly budget, lock camera list, source stills)
- Fallback: if no Meshy key → InstantMesh / existing ID stills on Kaggle

### Phase 1 — Hero factory (1)

1. Unlight + PS2-normalize best ID stills (`front`, `three_quarter`, `jacket`)
2. Meshy Image→3D (`meshy-t2.5`, target_polycount ≈ 5000–8000, texture `meshy-n1` or flat retexture prompt)
3. Import GLB → Blender cleanup (or headless bpy script on machine with Blender)
4. Render lock pack at fixed cameras → replace `locks/*.jpg`
5. Commit locks + catalog; keep GLB out of git if large (Blob / release asset)

### Phase 2 — Depth free frames (2) — **DONE (v26 · QA 3/5)**

1. Depth Anything V2 Small precompute in-notebook (40.1 s)
2. Free frames = depth RGB (Canny removed)
3. Black-mask RGB locks + prev_last bridge kept
4. Kaggle **v26** COMPLETE · overall **3/5** vs v24 **2/5** — cabin grounding + seam win; s03 blackout + mid-lock flashes remain  
   Write-up: `docs/qa-v26-depth-keyframe.md`

### Phase 2b — Rigid pins (v27) — **DONE (QA 3/5 vs v26 2/5 head-to-head)**

1. **8 × ~2.15s** segments · scene-matched locks · soft xfade  
2. Sheet flashes gone; **PS2 look weakened** (phone posterize locks)  
3. Write-up: `docs/qa-v27-rigid-pins.md`

### Phase 2c — Keyframe-stable (v28) — **DONE (QA overall 2/5; PS2_look 3)**

1. KF→KF morph · PS2 endpoints better; mid-seg smear/identity swap  
2. Write-up: `docs/qa-v28-keyframe-stable.md`

### Phase 2d — Staged rebuild (v29) — **IN FLIGHT**

1. Autobahn skit = shot grammar (hard cuts), not phone V2V plate  
2. 7 PS2 hold locks · hold-heavy Wan (16/17 black-mask) · soft xfade  
3. InstantMesh queue (Meshy declined) · invent back-center/right + console phone later  
4. Plan: `docs/qa-v29-staged-rebuild-plan.md` · branch `cursor/ps2-staged-rebuild-7695`

### Phase 3 — Scale out

- InstantMesh hero meshes from skit stills  
- Cabin proxy + console phone prop (safe screen texture)  
- Optional Blender MCP for lock re-renders

## Success criteria (vs v24)

| Axis | Target |
|---|---|
| Overall QA | ≥ 3/5 |
| Seams 4/8/12 s | No hard identity reset |
| Canny bleed | Gone (depth replaces Canny) |
| Identity | Same face/jacket language from mesh locks |
| Throughput | New clip = depth + schedule + generate; **no** new hero unless casting changes |

## Explicit non-goals

- Full COLMAP / 3DGS remodel of the iOS cabin
- Blender MCP as a hard dependency for MVP (nice-to-have for desktop)
- Meshy 3D→video as replacement for VACE restyle of the real plate
