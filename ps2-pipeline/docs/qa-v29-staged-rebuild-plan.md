# v29 — staged rebuild from Autobahn skit (hold-heavy)

Stand: 2026-12-08 (Europe/Vienna)  
Branch: `cursor/ps2-staged-rebuild-7695`  
Source: `ScreenRecording_12-08` → `input/skit_autobahn/source_demo.mp4`

## Why

v28 KF→KF morph recovered a little PS2 look but **lost structure** (overall 2/5).  
Skit is already PS2/machinima grammar: **hard cuts**, locked cameras, no phone shake, no NSFW, no flip.

## Recipe

1. Extract 7 shot stills → PS2 palette locks  
2. **Hold-heavy** WanVACE: black-mask almost all frames; one free mid frame  
3. Soft xfade between shots (short)  
4. InstantMesh queue for driver / front passenger / back-left / cabin (Meshy declined)  
5. Later: invent back-center, back-right, console phone for 5-up cabin project

## Shot list

| id | t_s | camera |
|---|---|---|
| k00_grab | 0.5 | driver→front passenger |
| k02_driver | 2.5 | hood→driver |
| k04_rear_shock | 4.2 | rear medium |
| k05_midback_pov | 5.5 | **master middle-back** |
| k07_rear_cu | 7.5 | rear CU |
| k09_driver_profile | 9.5 | side driver |
| k11_ots_glare | 11.0 | OTS passenger |

## Artifacts

| Path | Role |
|---|---|
| `scripts/extract_skit_locks.py` | Beat extract + PS2 |
| `scripts/build_staged_rebuild_bundle.py` | Hold-heavy bundle |
| `scripts/instantmesh_prepare.py` | Mesh queue (no Meshy) |
| `/opt/cursor/artifacts/v29_staged_holds_preview.mp4` | Stills assembly (no GPU) |
| `kaggle/ps2_v2v_source_control.ipynb` | v29 SaveAndRunAll |

## Success criteria

| Axis | Target vs v28 |
|---|---|
| PS2 look | ≥ 3, hold endpoints |
| Rigidity | ≥ 3 (no mid-morph melt) |
| Identity | stable per shot |
| Overall | ≥ 3 |
