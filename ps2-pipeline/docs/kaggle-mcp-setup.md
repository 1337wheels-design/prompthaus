# Kaggle MCP — efficient setup

**Yes — an official MCP exists.** Remote URL: `https://www.kaggle.com/mcp`  
Docs: [kaggle.com/docs/mcp](https://www.kaggle.com/docs/mcp) · Announcement: [Kaggle official MCP server](https://www.kaggle.com/blog/kaggles-official-mcp-server)

This agent probed the live endpoint: **76 tools** (notebooks, datasets, models, competitions, `get_accelerator_quota`, …). Notebook control tools include `save_notebook`, `create_notebook_session`, `get_notebook_session_status`, `cancel_notebook_session`, `download_notebook_output(_zip)`.

## Status in this Cloud Agent

| Item | Status |
|---|---|
| Official Kaggle MCP | exists (HTTP / event-stream) |
| Connected in this run | **no** — not in live tool catalog yet |
| Project config | `.cursor/mcp.json` now lists `kaggle` |
| Auth | needed for GPU quota / run notebook / download outputs |

Cloud Agents do **not** read `~/.cursor/mcp.json`. They use MCPs from [cursor.com/agents](https://cursor.com/agents) / team Plugins & MCPs / project config surfaces. After adding the server, **authorize on the Cloud Agents row** (separate from Desktop sign-in).

## Fastest setup (recommended): OAuth in Cursor

1. Confirm `.cursor/mcp.json` contains:

```json
"kaggle": { "url": "https://www.kaggle.com/mcp" }
```

2. In Cursor → **Customize → MCP**: enable **kaggle**.
3. Sign in / authorize (OAuth). For Cloud Agents: authorize the **Cloud / “Cursor’s servers”** row, not only Desktop.
4. Phone-verify your Kaggle account (required for GPU + Internet on notebooks).
5. Ask the agent: “Call `get_accelerator_quota`, then upload and run our benchmark notebook.”

No token in git. Prefer this over pasting KGAT into chat.

## Fallback: KGAT bearer token

1. Kaggle → Settings → **Generate New Token** (starts with `KGAT`).
2. Put it in Cursor secrets / env as `KAGGLE_API_TOKEN` (never commit).
3. Optional header form (Desktop `mcp.json` only if OAuth fails):

```json
"kaggle": {
  "url": "https://www.kaggle.com/mcp",
  "headers": {
    "Authorization": "Bearer ${env:KAGGLE_API_TOKEN}"
  }
}
```

Legacy `kaggle.json` username/key is **not** a Bearer token for MCP.

## Efficient GPU workflow once MCP is live

1. `get_accelerator_quota` — confirm ~30 GPU-h left  
2. `save_notebook` — push `ps2-pipeline/kaggle/benchmark_kaggle_gpu.ipynb` (or a Wan notebook)  
3. `create_notebook_session` — Accelerator **GPU T4 x2**, Internet on  
4. Poll `get_notebook_session_status`  
5. `download_notebook_output` / `_zip` — pull `benchmark_report.json` (+ later mp4)

Keep models as a **Kaggle Dataset** and attach them — avoids re-downloading into the 20 GB working disk every session.

## CLI fallback (no MCP)

```bash
# after placing credentials the Kaggle CLI expects (never commit)
pip install kaggle
kaggle kernels push -p ps2-pipeline/kaggle   # or kernels output pull
```

## Security

- Do not commit KGAT / `kaggle.json`  
- Treat MCP write tools (`create_notebook_session`, `save_notebook`, uploads) as spend/GPU-quota actions  
- Stop sessions when idle — open GPU sessions burn weekly quota
