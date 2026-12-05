# Kaggle Free GPU — Possible Output Benchmark (PS2 MVP)

Stand: 2026-12-05  
Ziel: Abschätzen, was ein **freier Kaggle-Account** für einen ersten PS2-Stil-Clip leisten kann.  
Live-Run auf Kaggle in diesem Cloud-Agent: **nicht möglich** (keine `~/.kaggle` Credentials).  
Zahlen unten = Plattform-Specs + veröffentlichte T4/Wan-Timings (Colab T4 ≈ gleiche GPU-Klasse).

## 1. Was Kaggle liefert (Free, phone-verified)

| Ressource | Wert | Quelle |
|---|---|---|
| Accelerator | **GPU T4 x2** (2× NVIDIA T4, **16 GB je Karte**, getrennte Devices — kein 32-GB-Pool) | [Kaggle Notebooks docs](https://www.kaggle.com/docs/notebooks) |
| CPU / RAM | 4 Cores / ~29 GB | dieselbe |
| Persistenter Disk | **20 GB** in `/kaggle/working` (+ ephemeral scratch) | dieselbe |
| Session | bis **12 h** GPU | dieselbe |
| Weekly GPU quota | **~30 h** (manchmal höher), Reset typ. Samstag 00:00 UTC | [Kaggle efficient GPU tips](https://www.kaggle.com/docs/efficient-gpu-usage) |
| Quota-Billing | **1 h Session = 1 h Quota**, auch bei 2× T4 | [Kaggle Staff](https://www.kaggle.com/discussions/product-feedback/361104) |
| P100 | retired **15 Sep 2026** → nur noch T4 x2 | Community/guides 2026 |

Wichtig: Idle Sessions fressen Quota. Session stoppen, wenn kein Render läuft.

## 2. Was für unseren MVP realistich passt

Pipeline-Ziel: **1 Clip**, ~4–5 s, 9:16 oder 832×480, erfundene Figur, I2V.

| Config | Passt auf 1× T4 16GB? | Erwartetes Output | Erwartete Zeit* | Disk-Druck |
|---|---|---|---|---|
| **Wan 2.2 TI2V 5B fp16** (ComfyUI) | ja | ~**33 Frames @ 832×480** ≈ **1.4 s @ 24 fps** (bestehende Kaggle-Notebooks) | Setup 20–40 min (Download); Inferenz oft **einige Minuten**/Clip nach Warmup | Modelle ~9.3 + 1.3 + 6.2 GB ≈ **17 GB** → `/tmp`-Symlink nötig |
| **Wan 2.2 I2V 14B GGUF Q4_K_M + LightX2V** | ja (knapp) | **~5 s @ 480p**, 81 Frames | ~**13 min**/Clip auf T4 (Colab-Notebook-Claim) | GGUF + VAE + Encoder: mehrere GB; 20 GB working eng |
| **Wan 2.2 I2V 14B Q4 @ 720p** | knapp | ~**4.5 s**, 73 Frames | ~**35 min**/Clip (Colab-Claim) | wie oben |
| **Wan 2.2 Animate 14B GGUF** | braucht oft **beide** T4 + GGUF Q3–Q6 | Character motion transfer | deutlich länger; Setup komplex | Modelle als **Kaggle Dataset** vorhalten |
| Full ComfyUI WebUI + Tunnel | möglich, fragil | interaktiv | Tunnel-Timeouts (z. B. 60 min free tunnels) | `/tmp` Hack |

\*Ohne First-Download. Erster Lauf der Woche kann 30–90 min nur für Weights kosten.

### Empfohlener Kaggle-MVP-Pfad

1. Phone verify + Internet + Accelerator **GPU T4 x2**  
2. Modelle nach `/tmp` (oder als Dataset mounten), nicht alles in `/kaggle/working`  
3. **Ein** Device nutzen (`cuda:0`) für 5B oder Q4-14B — zweite T4 idle lassen, außer Animate/Multi-GPU Workflow  
4. Output: **480p, ≤81 Frames, PS2-Stil-Prompt + negatives**  
5. Clip nach `/kaggle/working/output` kopieren → Notebook Output speichern

## 3. Wochenkapazität (Rechnung)

Annahmen nach Warmup: **15 min/Clip** (5B kurz) bis **20 min/Clip** (14B Q4 5s).

| Szenario | Clips / Woche bei 30 GPU-h |
|---|---|
| Nur Inferenzen, Models schon als Dataset | 30 h ÷ 0.25 h ≈ **~120 kurze 5B-Clips** (1.4 s) |
| Realistisch inkl. Idle/Setup/Fail | **~20–40** nutzbare Kurzclips |
| 14B Q4 5s @ ~13–20 min | **~60–90** theoretisch; **~15–30** realistisch |
| Ein Setup-Abend (Downloads) | −0.5–2 h Quota |

Für **einen** Proof-Clip reicht **&lt;1 GPU-Stunde** nach vorbereitetem Dataset.

## 4. Hardware-Self-Benchmark (Notebook)

Datei: [`kaggle/benchmark_kaggle_gpu.ipynb`](../kaggle/benchmark_kaggle_gpu.ipynb)

Misst auf der echten Session:

- `nvidia-smi` (Name, VRAM, Driver)
- Torch CUDA matmul TFLOPS-Probe (fp16/fp32)
- Freier Disk (`/kaggle/working`, `/tmp`)
- Empfohlene Config-Matrix als JSON nach `/kaggle/working/benchmark_report.json`

Kein voller Wan-Download im Default (spart Quota/Disk). Optional-Flag `RUN_WAN_SMOKE=1` für späteren Smoke.

## 5. Qualitätserwartung (PS2 Look)

Kaggle limitiert **Auflösung/Länge**, nicht den Stil:

- Stil kommt aus **Startbild + Prompt** (Low-poly, baked lighting, negatives gegen Photoreal)
- 480p / kurze Takes helfen dem Look und der T4-Stabilität  
- Character consistency über mehrere Clips: gleiches Referenzstill; LoRA-Training auf Free-Kaggle eher sekundär

## 6. Live-Run (2026-12-05, Europe/Vienna ~19:50–20:03)

Notebook: [coachfrank/benchmark-kaggle-gpu](https://www.kaggle.com/code/coachfrank/benchmark-kaggle-gpu) v5 via Kaggle MCP (`SaveAndRunAll`, `NvidiaTeslaT4`).  
Report: [`kaggle/artifacts/benchmark_report.json`](../kaggle/artifacts/benchmark_report.json). Clip: `/opt/cursor/artifacts/wan_smoke.mp4` (gitignored `*.mp4`).

| Messung | Wert |
|---|---|
| Hardware | **2× Tesla T4**, 15.64 GB je Device |
| fp16 matmul 4096 | **6.23 ms**/Iter |
| VAE load | **27.3 s** |
| Pipeline load (inkl. HF-Download) | **217.6 s** (~3.6 min) |
| Inference | **464.2 s** (~7.7 min) |
| Output | **832×480**, 17 Frames @ 16 fps ≈ **1.06 s**, ~182 KB, `status: ok` |
| End-to-end Phase B | ~**12.5 min** (18:50 → 19:03 UTC) |

Smoke-Qualität: Pipeline-Proof **pass**; Look noch nicht MVP (glitchy/smeared ohne Hero-Still / I2V-first-frame). Nächster Schritt: Character-Still + I2V.

## 7. Quellen

- [Kaggle Notebooks technical specs](https://www.kaggle.com/docs/notebooks)
- [Kaggle efficient GPU usage (≈30 h/week)](https://www.kaggle.com/docs/efficient-gpu-usage)
- [Kaggle Staff: 1h T4x2 = 1h quota](https://www.kaggle.com/discussions/product-feedback/361104)
- [Isi-dev Wan2.2 LightX2V Colab (T4 timings)](https://github.com/isi-dev/google-colab_notebooks/blob/main/wan2_2/wan22_Lightx2v.ipynb)
- [indiser/comfyui-kaggle-setup (Wan 2.2 5B @ 33f / 832×480)](https://github.com/indiser/comfyui-kaggle-setup)
- [kelvinweijun/wan-2.2-animate-comfyui-kaggle (14B GGUF on T4x2)](https://github.com/kelvinweijun/wan-2.2-animate-comfyui-kaggle)
