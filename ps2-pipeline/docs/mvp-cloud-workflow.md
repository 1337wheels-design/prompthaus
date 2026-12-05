# MVP Clip Workflow — Max Cloud/MCP vs Desktop

Stand: 2026-12-05  
Ziel: **ein erster abspielbarer Clip** (1 Szene, ~4–5s, 9:16, erfundene Figur, PS2-Look).  
Nicht: volle 3-Szenen-Pipeline oder Offline-Hardening.

## Inventory (dieser Cloud-Agent)

| Ressource | Status |
|---|---|
| GPU im Cloud-VM | **keine** (`nvidia-smi` fehlt) |
| Netz-Egress | unrestricted |
| `ffmpeg` | vorhanden |
| App-Secrets | **keine** gebunden (`AI_GATEWAY_API_KEY` usw. fehlen) |
| Self-hosted Cursor Worker (Desktop) | **0** connected |
| MCP `cursor-github` | ready |
| MCP `Vercel` | needsAuth |
| MCP `Browser-use` | broken (discovery error) |
| Cursor `GenerateImage` | verfügbar (explizite Image-Requests) |
| Cursor `publish-app` / Blob / Preview | verfügbar für Gallery-Hosting |
| computerUse / videoReview Subagents | verfügbar für QA |

**Blocker für echten Cloud-MVP-Render:** mindestens `AI_GATEWAY_API_KEY` (oder Provider-Keys) als Secret binden + Vercel MCP auth. Ohne Credits erzeugt die Gateway-Video-API nichts (Video braucht typischerweise ≥ \$10 Gateway-Credits).

---

## Track A — Cloud-heavy MVP (max MCPs + SaaS)

Idee: Jede Stufe hängt an einem Cloud-Service; Agent orchestriert, prüft, hostet.

### A0 — Secrets & Auth (einmalig)

| Secret / Auth | Wofür |
|---|---|
| `AI_GATEWAY_API_KEY` | Text, Image, Video über Vercel AI Gateway |
| optional `BLOB_READ_WRITE_TOKEN` | öffentliche URLs für I2V-Inputframes |
| Vercel MCP `mcp_auth` | Deploy/Preview/Logs |
| optional ElevenLabs / Cartesia Key | falls TTS nicht über Gateway läuft |

Bindung: `cursor-cloud-bind-app-secrets` → User setzt Werte im Cursor-Dashboard (nie in Chat pasten).

### A1 — Skript (LLM via AI Gateway)

- Model z. B. `openai/gpt-5.2` oder `anthropic/claude-sonnet-4.5` über Gateway
- Output: 1 Scene-Objekt im bestehenden `scenes.json`-Schema
- MCP/Tooling drumherum: Agent schreibt Datei → `cursor-github` zeigt Diff/PR → optional Issue-Kommentar mit Prompt-Version

### A2 — Charakter-Still (Image)

Zwei parallele Optionen (beide cloud):

1. **Cursor `GenerateImage`** — schnell für Styling-Tests (kein Gateway nötig)
2. **AI Gateway Image-Modelle** (Flux / GPT-Image / Gemini Image) — produktionsnäher, speicherbar als Blob

Prompt-Disziplin: PS2 low-poly, baked lighting, harte Kanten; Negative: photoreal, dof, modern CGI.

Output: `hero_s01.png` → Vercel Blob (öffentliche HTTPS-URL für I2V).

### A3 — Image-to-Video (AI Gateway)

Bevorzugt für Damien-ähnlichen Look (kurz, stilgebunden):

| Model | Rolle |
|---|---|
| `bytedance/seedance-2.5` oder `…-flash` | I2V, stark in Shorts-Nische |
| `klingai/kling-v3.0-i2v` | Alternative / Fallback |
| `alibaba/wan-v2.6-i2v` | Fallback Richtung lokaler Wan-Stack |

Aufruf über AI SDK 6 `experimental_generateVideo` mit `frameImages: [{ frameType: 'first_frame', image: blobUrl }]`, `duration: 5`, Aspect 9:16 wenn vom Modell unterstützt.

### A4 — Stimme (Cloud TTS)

- Gateway-Text → kurzer Monolog (schon in Szene)
- TTS: ElevenLabs / Cartesia / OpenAI TTS (je nach verfügbarem Key)
- Falls Modell Audio mitgeneriert (`generateAudio: true` bei Kling/Seedance wo verfügbar): TTS-Stufe überspringbar für MVP

### A5 — Schnitt (Cloud-VM CPU)

- `ffmpeg` auf dem Agent-VM: Clip + WAV + optional Title-Card → `mvp_s01.mp4`
- Kein GPU nötig

### A6 — QA mit MCPs/Subagents (maximale Tool-Kette)

1. **videoReview** Subagent — visuelle PS2-Checkliste (Low-poly? Identity? Drift?)
2. **computerUseV2** — Preview-Seite im Browser öffnen, Clip abspielen
3. **Browser-use** MCP — sobald auth/repair ok: Landing/Preview crawlen
4. **cursor-github** — Artefakt-Links / Check-Status auf PR kommentieren
5. **Vercel MCP** — Preview-Deploy der Gallery (`ps2-pipeline/web` + Clip)

### A7 — Hosting / Delivery

| Service | Nutzen |
|---|---|
| Vercel Preview (bestehendes prompthaus Project) | `web/` + static `mvp/` Assets |
| `cursor-cloud-publish-app` | standalone Clip-Player App |
| Vercel Blob | Source-of-truth für PNG/MP4 URLs |
| GitHub Release / PR artifact comment | Nachvollziehbarkeit |

### A — Minimaler Happy Path (was wirklich für „first clip“ reicht)

```text
Secret binden
  → Gateway: 1 Image (Charakter in Szene)
  → Blob upload (URL)
  → Gateway: Seedance/Kling I2V 5s
  → ffmpeg mux (+ optional TTS)
  → publish-app / Vercel preview
  → videoReview QA
```

Geschätzte Cloud-Kosten (grob, Stand Doku): ein 5s Kling-Std-Clip ≈ \$0.85; Seedance nach Token/Frame-Pricing oft teurer. Image + LLM vernachlässigbar dagegen. Gateway-Mindestguthaben für Video beachten.

### A — Orchestrations-Diagramm (MCP-lastig)

```text
[User Intent]
    │
    ├─ cursor-cloud bind-app-secrets
    ├─ Vercel mcp_auth
    │
    ▼
[Cloud Agent]
    ├─ AI Gateway (LLM) ──────────► scenes.json (1 Szene)
    ├─ GenerateImage / Gateway ───► hero.png
    ├─ Vercel Blob ───────────────► https://…/hero.png
    ├─ AI Gateway Video ──────────► clip.mp4
    ├─ TTS API (optional) ────────► voice.wav
    ├─ ffmpeg ────────────────────► mvp.mp4
    ├─ publish-app / Vercel ──────► Preview URL
    ├─ videoReview + computerUse ─► QA report
    └─ cursor-github ─────────────► PR comment + CI watch
```

---

## Track B — Desktop Computer (lokal + Hybrid)

Desktop ändert die Gleichung: **VRAM statt Credits**, und Cursor Self-hosted Worker kann Cloud-Agent-Jobs auf deine Maschine legen.

### B1 — Was der Desktop einzigartig kann

| Fähigkeit | Cloud-VM hier | Desktop |
|---|---|---|
| Wan 2.2 / ComfyUI 14B | nein (kein GPU) | ja (≈12–24GB+ VRAM) |
| Qwen-Image lokal | nein | ja |
| Qwen3-TTS lokal | CPU möglich, langsam | GPU schneller |
| Blender Depth/Pose Control | theoretisch CPU | praktisch sinnvoll |
| Offline nach Model-Download | nein für Gen | ja |
| Kosten pro Clip | API-Credits | Strom + Zeit |
| Iteration Latency | Queue/API | lokal, nach Warmup |

### B2 — Desktop-only Offline-MVP (Handoff-konform)

Entspricht Meilensteinen 2–4 in `README.md`:

1. ComfyUI `@127.0.0.1:8188` (kein `--listen`)
2. Charakter-Still mit Qwen-Image (+ Referenzblatt)
3. Wan 2.2 I2V / TI2V-5B für 1 Clip
4. Qwen3-TTS → WAV
5. ffmpeg → `final.mp4`

VRAM-Richtwerte (orientierend):

- **8GB:** eher Wan 1.3B / stark quantisiert / Lightning-LoRA; eng
- **12GB:** TI2V-5B / fp8 + 4-step LoRA machbar
- **24GB:** Wan 14B Fun Control / Animate komfortabler

### B3 — Desktop als Cursor Self-hosted Worker (Hybrid Max)

Auf dem Desktop:

```bash
agent login
agent worker start
```

Dann kann dieser Cloud-Agent Jobs auf **deine GPU** legen (`list-self-hosted-workers` zeigt den Worker). Pattern:

- Cloud Agent: Orchestrierung, GitHub, Vercel, QA, Secrets
- Desktop Worker: ComfyUI-Renders, schwere Modelle
- Optional weiter AI Gateway für Skript/TTS, wenn lokal unerwünscht

Das ist der Weg „möglichst viele MCPs **und** Desktop-Power“.

### B4 — Desktop + Cloud APIs (ohne ComfyUI)

Auf dem Desktop dieselbe Gateway-Pipeline wie Track A, nur mit lokaler ffmpeg-UI (DaVinci/CapCut) und schnellerem File-Handling. Sinnvoll wenn:

- GPU &lt; 12GB
- du Seedance-Look willst ohne Wan-Tuning
- du Iteration über Credits statt Setup-Zeit kaufst

---

## Empfohlene Reihenfolge für *dieses* Repo

1. **Jetzt (Plan → Secrets):** `AI_GATEWAY_API_KEY` binden, Vercel MCP auth, optional Blob token  
2. **MVP Track A (1 Clip):** Image → Seedance/Kling I2V → ffmpeg → Preview  
3. **QA:** videoReview + Preview-Link auf PR #19  
4. **Parallel Desktop:** Worker starten ODER lokales ComfyUI nach Meilenstein 2  
5. **Später:** Multi-Scene, Character consistency LoRA, optional Blender control video

## Abnahmekriterium MVP

- Ein MP4, ~4–5s, Hochformat, erfundene Figur erkennbar im PS2-ish Look  
- Quelle der Assets nachvollziehbar (Blob URLs + `scenes.json`)  
- Preview-URL oder `publish-app` Player  
- Keine Realperson-Gesichter/-Stimmen

## Offene Entscheidungen (User)

1. Cloud-MVP (Track A) jetzt freigeben — inkl. Gateway-Credits?  
2. Welche TTS: Gateway-Audio mit Video, oder separates ElevenLabs?  
3. Desktop: VRAM-Größe? Self-hosted Worker gewünscht?  
4. Bleibt die Offline-Sicherheitsregel für die *CLI* bestehen, während Track A ein separates `cloud/`-Modul wird?
