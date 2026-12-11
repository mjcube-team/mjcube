# MJCube

MJCube is an internal **data space** for small and mid-sized companies. A crawler ingests company documents, builds a full-text index with metadata and access rights (ACLs), and exposes it to any AI host (Cursor, Claude, Copilot, …) through an **MCP server**.

This README is the onboarding page: follow it top to bottom to go from a fresh Windows machine to a working MCP server in Cursor. For transport options, security settings, and client details, see [`docs/mcp-server.md`](docs/mcp-server.md).

## Architecture

```
Sources → Connectors → Extraction → Normalization (+ ACL)
        → Chunking / full-text index (SQLite FTS5) → Store
        → MCP server (search, document resources, audit log; stdio + Streamable HTTP)
```

Stage 1 is intentionally lean:

- Filesystem connector, fed with the synthetic sample company in `data/musterfirma/` ("Musterfirma GmbH")
- SQLite FTS5 full-text search instead of embeddings (no heavy dependencies)
- Read-only MCP tools and resources, ACL filtering, audit log

More detail: [`docs/architecture.md`](docs/architecture.md).

## Prerequisites

- **Windows 10/11** with PowerShell (the commands below are PowerShell)
- **Python 3.11 or newer** (CI uses 3.13). Check with `py -3 --version`; install from [python.org](https://www.python.org/downloads/) with the "py launcher" option enabled.
- **Git**
- **Cursor** (to use the server from an AI host)

## Setup

Run every command from the **repository root** (the folder that contains `pyproject.toml`).

### 1. Clone

```powershell
git clone https://github.com/mjcube-team/mjcube.git
cd mjcube
```

You can clone anywhere; the examples below assume `C:\Users\<you>\mj\mjcube`. Replace that path with your own.

### 2. Create a virtual environment and install

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -e .
```

This installs MJCube in editable mode plus three commands into `.venv\Scripts\`: `mjcube-ingest`, `mjcube-mcp`, and `mjcube-mcp-http`.

You do not need to activate the venv; the commands below call `.\.venv\Scripts\...` directly. If you prefer to activate it, run `.\.venv\Scripts\Activate.ps1` (if PowerShell blocks scripts: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).

### 3. Build the index

```powershell
.\.venv\Scripts\mjcube-ingest --reset
```

Success looks like one `indexed ...` line per sample document, ending with:

```
done: 5 documents -> C:\Users\<you>\mj\mjcube\data\index\mjcube.db
```

The index (`data/index/mjcube.db`) and audit log (`data/index/audit.jsonl`) are created inside the repo and are git-ignored. Re-run this command whenever the source documents change. To index a different folder, pass `--root <folder>`.

For a larger **authentic** corpus (public Mittelstand / industrial knowledge from [SMP](https://smp-prototypen.de) and [Machine Schema](https://machineschema.com/), CC BY 4.0), see [`docs/authentic-dataset.md`](docs/authentic-dataset.md):

```powershell
.\.venv\Scripts\mjcube-ingest --reset --root data\authentic
```

### 4. Run the smoke test

```powershell
.\.venv\Scripts\python scripts\smoke_mcp.py
```

This starts the server over stdio and over HTTP (with a test token), checks that an HTTP request without a token is rejected, and calls the `search` and `list_sources` tools on both transports. The HTTP server's own `INFO` log lines are interleaved; success looks like these lines plus exit code 0:

```
[stdio] ok: tools=['list_sources', 'search']
[http] ok: request without token rejected (401)
[http] ok: tools=['list_sources', 'search']
all smoke tests passed
```

If this passes, your setup is complete.

### 5. Optional: MCP tool playground (local web UI)

With the HTTP server already running on port 8000, start the developer playground:

```powershell
.\.venv\Scripts\mjcube-mcp-http --host 127.0.0.1 --port 8000
# other terminal:
.\.venv\Scripts\python scripts\mcp_test_ui.py
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/). The UI loads tools from the MCP endpoint, lets you edit JSON arguments, inspect `inputSchema`, copy a client/curl snippet, and run `call_tool` with latency in the response panel (`Ctrl+Enter`).

![MJCube MCP playground — search tool with JSON args and structured response](docs/images/mcp-playground.png)

## Running the MCP server

### stdio (local, single user)

```powershell
.\.venv\Scripts\mjcube-mcp
```

The server speaks MCP over stdin/stdout, so it prints nothing and waits for a client. You normally do not start it by hand: Cursor launches it from `mcp.json` (see below). Stop it with `Ctrl+C`.

### Streamable HTTP (shared team server)

Local only (loopback, no token required):

```powershell
.\.venv\Scripts\mjcube-mcp-http --port 8000
```

Reachable by the team on the LAN (a token is required for any non-loopback bind):

```powershell
$env:MJCUBE_HTTP_TOKEN = .\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(32))"
$env:MJCUBE_HTTP_TOKEN   # share this value with the team out of band, never commit it
.\.venv\Scripts\mjcube-mcp-http --host 0.0.0.0 --port 8000
```

The endpoint is `http://<server-host>:8000/mcp`. Clients must send `Authorization: Bearer <token>`. The server speaks plain HTTP; for access over the internet, put it behind a TLS reverse proxy or a VPN (see [`docs/mcp-server.md`](docs/mcp-server.md)). You may need to allow port 8000 in Windows Firewall.

## Connecting Cursor

Edit `%USERPROFILE%\.cursor\mcp.json` (global) or `.cursor\mcp.json` in a project. Use **one** of the two entries below, then open Cursor → **Settings → MCP**, enable `mjcube`, and check that it lists the tools `search` and `list_sources`.

### Option A: stdio (local server)

Cursor starts the server itself. Use the absolute path to your clone and double the backslashes:

```json
{
  "mcpServers": {
    "mjcube": {
      "command": "C:\\Users\\<you>\\mj\\mjcube\\.venv\\Scripts\\mjcube-mcp.exe"
    }
  }
}
```

### Option B: HTTP (team server, with token)

```json
{
  "mcpServers": {
    "mjcube": {
      "url": "http://<server-host>:8000/mcp",
      "headers": { "Authorization": "Bearer ${env:MJCUBE_HTTP_TOKEN}" }
    }
  }
}
```

`${env:MJCUBE_HTTP_TOKEN}` is read from your user environment. Set it once, then restart Cursor:

```powershell
[Environment]::SetEnvironmentVariable("MJCUBE_HTTP_TOKEN", "<token>", "User")
```

For a server on your own machine, use `http://127.0.0.1:8000/mcp`.

### Verify in Cursor

Ask the agent, for example: *"Use the mjcube search tool to find documents about Hydraulikpumpe."* It should call `search` and return passages from `technik/produkt_hydraulik.md`. Asking it to call `list_sources` should list the five sample documents.

## MCP tools and resources

| Name | Kind | Purpose |
| --- | --- | --- |
| `search(query, max_results=5, principal="all")` | tool | Full-text search over the index, ACL-filtered |
| `list_sources(principal="all")` | tool | List indexed documents the principal may read |
| `kb://document/{doc_id}` | resource | Full text of one document |

All tools are read-only, and every call is written to the audit log. `principal` is one of the sample roles from `data/musterfirma/acls.json` (`all`, `vertrieb`, `technik`, `hr`, `gf`). In stage 1 the caller supplies the principal, so ACL filtering is advisory; see the known limitations in [`docs/mcp-server.md`](docs/mcp-server.md).

## Troubleshooting

- **`py` is not recognized**: reinstall Python with the py launcher, or use `python` instead of `py -3`.
- **`search` and `list_sources` return empty lists**: the index is empty; run `.\.venv\Scripts\mjcube-ingest --reset`.
- **`Refusing to bind 0.0.0.0 without MJCUBE_HTTP_TOKEN`**: set `$env:MJCUBE_HTTP_TOKEN` in the same PowerShell session before starting the HTTP server.
- **Cursor shows the server as failed**: check that the `command` path in `mcp.json` exists and uses `\\`, and that the HTTP server is running and reachable.

## Repository layout

- `src/mjcube/` – connectors, pipeline, store, MCP server, CLI
- `data/musterfirma/` – synthetic sample company documents and ACLs
- `data/authentic/` – authentic public Mittelstand/industrial corpus (see [`docs/authentic-dataset.md`](docs/authentic-dataset.md))
- `docs/mcp-server.md` – MCP server reference (transports, configuration, clients)
- `docs/architecture.md` – architecture summary
- `scripts/smoke_mcp.py` – end-to-end smoke test
- `scripts/mcp_test_ui.py` – local developer playground for MCP tools (see screenshot above)
- `docs/images/mcp-playground.png` – playground screenshot used in this README

## Team

Maximilian Leukam · Julian Claßen · Julian Mitterer · Jonas Schröder
University of Passau, B.Sc. Artificial Intelligence
