# PS2 Pipeline (lokal, offline)

Lokales Python-CLI, das aus `input/scenes.json` später ein Hochformat-Video (9:16) mit **erfundenen** Charakteren im PS2-Stil erzeugt.

**Meilenstein 1 (dieser Stand):** Gerüst, Schema-Validierung, `--dry-run`, Tests. Noch keine Modelle.

Hintergrund / Reverse Engineering der öffentlichen 3DDamien-Methode: [`docs/reverse-engineering.md`](docs/reverse-engineering.md)

MVP-Plan (Cloud/MCP-maximal vs Desktop): [`docs/mvp-cloud-workflow.md`](docs/mvp-cloud-workflow.md)

Kaggle free-GPU benchmark (expected output + notebook): [`docs/kaggle-benchmark.md`](docs/kaggle-benchmark.md) · [`kaggle/benchmark_kaggle_gpu.ipynb`](kaggle/benchmark_kaggle_gpu.ipynb)

Kaggle MCP setup (official `https://www.kaggle.com/mcp`): [`docs/kaggle-mcp-setup.md`](docs/kaggle-mcp-setup.md)

Exact source-clip V2V (control video → PS2 restyle): [`docs/v2v-source-control.md`](docs/v2v-source-control.md) · [`kaggle/ps2_v2v_source_control.ipynb`](kaggle/ps2_v2v_source_control.ipynb)

Identity feed-in / keyframe lock: [`docs/identity-feedin.md`](docs/identity-feedin.md) · [`docs/anchoring-first-principles.md`](docs/anchoring-first-principles.md) · [`docs/qa-v24-keyframe-lock.md`](docs/qa-v24-keyframe-lock.md) · `input/bundle/control_source/`

**Scalable next:** Meshy-style asset factory + depth VACE — [`docs/scalable-asset-factory.md`](docs/scalable-asset-factory.md) · [`assets/catalog.json`](assets/catalog.json) · [`docs/qa-v26-depth-keyframe.md`](docs/qa-v26-depth-keyframe.md) (v26 QA **3/5**) · [`docs/qa-v27-rigid-pins.md`](docs/qa-v27-rigid-pins.md) (v27 QA **3/5**) · [`docs/qa-v28-keyframe-stable.md`](docs/qa-v28-keyframe-stable.md) (v28 QA **2/5**) · [`docs/qa-v29-staged-rebuild-plan.md`](docs/qa-v29-staged-rebuild-plan.md) (v29 staged holds)

## Sicherheitsregeln (Laufzeit)

- Keine Cloud-APIs, kein Datenabfluss — nur Verbindungen zu `127.0.0.1` / `localhost`
- Keine Secrets / `.env`-Nutzung im Code
- Nur erfundene Figuren, keine realen Gesichter/Stimmen
- FFmpeg später nur mit Argumentliste (`shell=False`)
- Modelle nur nach Rückfrage installieren

## Setup

```bash
cd ps2-pipeline
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Befehle (Meilenstein 1)

```bash
ps2-pipeline validate
ps2-pipeline --dry-run
ps2-pipeline plan --json
pytest
```

## Architektur (Ziel)

| Stufe | Werkzeug | Status |
|---|---|---|
| 1 Skript | lokales LLM (Ollama) | geplant |
| 2 Bilder | ComfyUI + Qwen-Image | geplant |
| 3 Stimme | Qwen3-TTS | geplant |
| 4 Video | ComfyUI + Wan 2.2 | geplant |
| 5 Schnitt | FFmpeg | geplant |

## Web-Übersicht

Statische Erklärung unter `web/index.html` — kein Generator, nur Dokumentation und Client-seitige Schema-Checks.
