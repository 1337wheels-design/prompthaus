# Kaggle MCP — efficient setup

**Yes — an official MCP exists.** Remote URL: `https://www.kaggle.com/mcp`  
Docs: [kaggle.com/docs/mcp](https://www.kaggle.com/docs/mcp) · Announcement: [Kaggle official MCP server](https://www.kaggle.com/blog/kaggles-official-mcp-server)

Live probe: **76 tools** (notebooks, datasets, models, competitions, `get_accelerator_quota`, …). Notebook control: `save_notebook`, `create_notebook_session`, `get_notebook_session_status`, `cancel_notebook_session`, `download_notebook_output(_zip)`.

## Status (Cloud Agent retry)

| Item | Status |
|---|---|
| Official Kaggle MCP | exists (HTTP / event-stream) |
| Namespace in this run | **ready** — tools listed |
| Auth | **blocked without KGAT** — see below |
| Project config | `.cursor/mcp.json` lists `kaggle` |

### Why OAuth fails on Cloud / iOS

Calling Kaggle’s `authorize` from a Cloud Agent returns:

```text
Redirect uri must be a localhost uri:
"https://www.cursor.com/agents/mcp/oauth/callback"
```

Kaggle’s OAuth only accepts **localhost** redirect URIs. Cursor Cloud/iOS use a hosted callback, so **browser OAuth cannot complete for Cloud Agents**. Desktop Cursor (localhost) can still use OAuth.

**Use a KGAT bearer token for Cloud Agents and the iOS app.**

## Cloud Agents + iOS (required path)

1. On Kaggle: [Settings](https://www.kaggle.com/settings) → **Generate New Token** → copy token starting with `KGAT`.
2. Open [cursor.com/agents](https://cursor.com/agents) (Safari on iPhone is fine).
3. Tap **`+`** left of the prompt → **MCP Servers** → **Add MCP** → **Custom MCP**  
   (or edit the existing `kaggle` entry).
4. Configure:
   - **Type:** HTTP  
   - **Name:** `kaggle`  
   - **URL:** `https://www.kaggle.com/mcp`  
   - **Headers:** `Authorization` = `Bearer KGAT…`  
     Paste the token **literally** — `${env:…}` does **not** resolve in Cloud Agent MCP configs. Headers are encrypted at rest.
5. Enable **kaggle**, then start a **new** agent (existing runs keep the old unauthenticated connection).
6. In the **iOS app**, when launching a run, select **kaggle** in the MCP picker.

Smoke test for the agent: call `get_accelerator_quota`. Expected: weekly GPU/TPU usage, not `Unauthenticated`.

Do **not** paste the KGAT into chat. Put it only in the MCP header field on cursor.com/agents.

## Desktop Cursor (optional OAuth)

`.cursor/mcp.json` already has:

```json
"kaggle": { "url": "https://www.kaggle.com/mcp" }
```

Then **Customize → MCP → enable kaggle → Authorize**. Desktop OAuth works because the redirect is localhost. That sign-in does **not** apply to Cloud/iOS.

If Desktop OAuth fails, use the same KGAT header form (Desktop `mcp.json`):

```json
"kaggle": {
  "url": "https://www.kaggle.com/mcp",
  "headers": {
    "Authorization": "Bearer ${env:KAGGLE_API_TOKEN}"
  }
}
```

Legacy `kaggle.json` username/key is **not** a Bearer token for MCP.

## Efficient GPU workflow once MCP is authenticated

1. `get_accelerator_quota` — confirm ~30 GPU-h left  
2. `save_notebook` — push `ps2-pipeline/kaggle/benchmark_kaggle_gpu.ipynb` (or a Wan notebook)  
3. `create_notebook_session` — Accelerator **GPU T4 x2**, Internet on  
4. Poll `get_notebook_session_status`  
5. `download_notebook_output` / `_zip` — pull `benchmark_report.json` (+ later mp4)

Phone-verify the Kaggle account (required for GPU + Internet). Keep models as a **Kaggle Dataset** and attach them — avoids re-downloading into the 20 GB working disk every session.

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
