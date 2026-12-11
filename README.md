# MJCube

MJCube is an internal **data space** for small and mid-sized companies. A crawler ingests company documents, builds a full-text index with metadata and access rights (ACLs), and exposes it to any AI host (Cursor, Claude, Copilot, …) through an **MCP server**.

Welcome! This README takes you from a fresh clone to a working MCP server in Cursor. Commands are given for **Windows (PowerShell)** and **macOS / Linux (bash/zsh)**. Want to contribute? Read [`CONTRIBUTING.md`](CONTRIBUTING.md) after setup.

## Documentation map

| Document | Read it when you want to… |
| --- | --- |
| This README | set up, run, and connect the server |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | open a branch/PR, run checks, follow the code style |
| [`docs/architecture.md`](docs/architecture.md) | understand the pipeline and what comes next |
| [`docs/mcp-server.md`](docs/mcp-server.md) | look up transports, all `MJCUBE_*` settings, security, other clients |
| [`docs/authentic-dataset.md`](docs/authentic-dataset.md) | index the larger, real-world test corpus |

## Architecture in one picture

```
Sources → Connectors → Extraction → Normalization (+ ACL)
        → Chunking / full-text index (SQLite FTS5) → Store
        → MCP server (search, document resources, audit log; stdio + Streamable HTTP)
```

Stage 1 is intentionally lean: a filesystem connector, SQLite FTS5 instead of embeddings (no heavy dependencies), and read-only MCP tools with ACL filtering and an audit log. Details: [`docs/architecture.md`](docs/architecture.md).

## Prerequisites

- **Python 3.11 or newer** (CI uses 3.13)
  - Windows: install from [python.org](https://www.python.org/downloads/) with the "py launcher" option; check with `py -3 --version`.
  - macOS: `brew install python@3.13` (or python.org); check with `python3 --version`.
  - Debian/Ubuntu: `sudo apt install python3 python3-venv`; check with `python3 --version`.
- **Git**
- **Cursor** (to use the server from an AI host)

## Quick start (one command)

From the repository root, the cross-platform task runner [`scripts/dev.py`](scripts/dev.py) creates `.venv/`, installs MJCube, builds the sample index, and runs the smoke test:

```powershell
# Windows
git clone https://github.com/mjcube-team/mjcube.git
cd mjcube
py -3 scripts\dev.py setup
```

```bash
# macOS / Linux
git clone https://github.com/mjcube-team/mjcube.git
cd mjcube
python3 scripts/dev.py setup
```

It ends with `all smoke tests passed` and `Setup complete.` You can then jump to [Connecting Cursor](#connecting-cursor). The manual steps below do the same thing, one by one.

`dev.py` also has `ingest`, `smoke`, `stdio`, `http`, and `playground` commands; run `python scripts/dev.py --help` for the list. Extra arguments are passed through, e.g. `python scripts/dev.py ingest --root data/authentic`.

## Manual setup

Run every command from the **repository root** (the folder that contains `pyproject.toml`). You can clone anywhere; examples use `C:\Users\<you>\mj\mjcube` (Windows) and `~/mj/mjcube` (macOS/Linux). Replace them with your own path.

### 1. Create a virtual environment and install

```powershell
# Windows
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -e .
```

```bash
# macOS / Linux
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e .
```

This installs MJCube in editable mode (code changes apply without reinstalling) plus three commands in `.venv\Scripts\` (Windows) or `.venv/bin/` (macOS/Linux): `mjcube-ingest`, `mjcube-mcp`, and `mjcube-mcp-http`.

You do not need to activate the venv; the commands below call it by path. To activate it anyway: `.\.venv\Scripts\Activate.ps1` (Windows; if PowerShell blocks scripts, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`) or `source .venv/bin/activate` (macOS/Linux).

### 2. Build the index

```powershell
.\.venv\Scripts\mjcube-ingest --reset      # Windows
```

```bash
.venv/bin/mjcube-ingest --reset            # macOS / Linux
```

Success looks like one `indexed ...` line per sample document, ending with:

```
done: 5 documents -> <your clone>/data/index/mjcube.db
```

The index (`data/index/mjcube.db`) and audit log (`data/index/audit.jsonl`) live inside the repo and are git-ignored. Re-run this whenever the source documents change. By default it indexes the synthetic sample company in `data/musterfirma/` ("Musterfirma GmbH"); pass `--root <folder>` to index something else, e.g. the larger [authentic corpus](docs/authentic-dataset.md):

```powershell
.\.venv\Scripts\mjcube-ingest --reset --root data\authentic      # Windows
```

```bash
.venv/bin/mjcube-ingest --reset --root data/authentic            # macOS / Linux
```

### 3. Run the smoke test

The smoke test expects the **Musterfirma** index (it searches for `Hydraulikpumpe`), so re-run step 2 without `--root` if you switched corpora.

```powershell
.\.venv\Scripts\python scripts\smoke_mcp.py      # Windows
```

```bash
.venv/bin/python scripts/smoke_mcp.py            # macOS / Linux
```

It starts the server over stdio and over HTTP (with a test token), checks that an HTTP request without a token is rejected, calls `search` and `list_sources` on both transports, and checks the ACLs (`technik` must not see HR data, an unknown principal must be rejected). The HTTP server's `INFO` log lines are interleaved; success looks like these lines plus exit code 0:

```
[stdio] ok: tools=['list_sources', 'search']
[stdio] ok: ACLs (technik/hr filtered, unknown principal rejected)
[http] ok: request without token rejected (401)
[http] ok: tools=['list_sources', 'search']
[http] ok: ACLs (technik/hr filtered, unknown principal rejected)
all smoke tests passed
```

If this passes, your setup is complete.

## Running the MCP server

On macOS/Linux, replace `.\.venv\Scripts\` with `.venv/bin/` in every command below.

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
# Windows
$env:MJCUBE_HTTP_TOKEN = .\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(32))"
$env:MJCUBE_HTTP_TOKEN   # share this value with the team out of band, never commit it
.\.venv\Scripts\mjcube-mcp-http --host 0.0.0.0 --port 8000
```

```bash
# macOS / Linux
export MJCUBE_HTTP_TOKEN="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')"
echo "$MJCUBE_HTTP_TOKEN"   # share out of band, never commit it
.venv/bin/mjcube-mcp-http --host 0.0.0.0 --port 8000
```

The endpoint is `http://<server-host>:8000/mcp`. Clients must send `Authorization: Bearer <token>`. The server speaks plain HTTP; for access over the internet, put it behind a TLS reverse proxy or a VPN (see [`docs/mcp-server.md`](docs/mcp-server.md)). You may need to allow port 8000 in your firewall.

### MCP tool playground (local web UI)

A small developer UI for trying tools without an AI host. Start the HTTP server first, then the playground in a second terminal:

```powershell
.\.venv\Scripts\mjcube-mcp-http --port 8000
# second terminal:
.\.venv\Scripts\python scripts\mcp_test_ui.py
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/). The UI loads tools from the MCP endpoint, lets you edit JSON arguments, inspect `inputSchema`, copy a client/curl snippet, and run `call_tool` with latency in the response panel (`Ctrl+Enter`). It targets `http://127.0.0.1:8000/mcp` by default; use `--mcp-url` or `MJCUBE_MCP_URL` for another server, and set `MJCUBE_HTTP_TOKEN` if that server requires a token. The playground only listens on loopback. The token is sent only to the configured `--mcp-url`. The endpoint field in the UI can switch to other `localhost` servers (without the token), but not to remote hosts. Requests from other websites are rejected.

![MJCube MCP playground — search tool with JSON args and structured response](docs/images/mcp-playground.png)

## Connecting Cursor

Edit your global `mcp.json` (Windows: `%USERPROFILE%\.cursor\mcp.json`; macOS/Linux: `~/.cursor/mcp.json`) or `.cursor/mcp.json` in a project. Use **one** of the entries below, then open Cursor → **Settings → MCP**, enable `mjcube`, and check that it lists the tools `search` and `list_sources`.

### Option A: stdio (local server)

Cursor starts the server itself. Use the **absolute** path to your clone; on Windows, double the backslashes.

```json
{
  "mcpServers": {
    "mjcube": {
      "command": "C:\\Users\\<you>\\mj\\mjcube\\.venv\\Scripts\\mjcube-mcp.exe"
    }
  }
}
```

```json
{
  "mcpServers": {
    "mjcube": {
      "command": "/Users/<you>/mj/mjcube/.venv/bin/mjcube-mcp"
    }
  }
}
```

The first block is for Windows, the second for macOS (on Linux the path starts with `/home/<you>/`). To point the server at a different index, add `"env": { "MJCUBE_DB": "<absolute path to mjcube.db>" }` to the entry.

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
# Windows
[Environment]::SetEnvironmentVariable("MJCUBE_HTTP_TOKEN", "<token>", "User")
```

```bash
# macOS / Linux: add to ~/.zshrc or ~/.bashrc, then start Cursor from a new shell
export MJCUBE_HTTP_TOKEN="<token>"
```

For a server on your own machine, use `http://127.0.0.1:8000/mcp` (no token needed on loopback).

### Verify in Cursor

Ask the agent, for example: *"Use the mjcube search tool with principal technik to find documents about Hydraulikpumpe."* It should call `search` and return passages from `technik/produkt_hydraulik.md`. Without a principal, the tools use `all`, which only sees public documents (in the sample: just `README.md`), so the same search returns nothing. Asking for `list_sources` as `technik` should list three documents: `README.md` and the two `technik/` files.

## MCP tools and resources

| Name | Kind | Purpose |
| --- | --- | --- |
| `search(query, max_results=5, principal="all")` | tool | Full-text search over the index, ACL-filtered |
| `list_sources(principal="all")` | tool | List indexed documents the principal may read |
| `kb://document/{doc_id}` | resource | Full text of one document |

All tools are read-only, and every call is written to the audit log. `principal` must be a role named in the indexed `acls.json` (`all`, `vertrieb`, `technik`, `hr`, `gf` in both corpora). Unknown or misspelled principals (for example `Technik`) are rejected with an error, not treated as `all`. A role sees the documents whose ACL lists it, plus public documents (ACL contains `all`). There is no superuser. In the Musterfirma sample each role sees only its own folder, and `gf` sees everything because every ACL lists it. In stage 1 the caller supplies the principal, so ACL filtering is advisory. See [ACLs and principals](docs/mcp-server.md#acls-and-principals) for the details.

## Environment variables

| Variable | Default | Used by |
| --- | --- | --- |
| `MJCUBE_DB` | `data/index/mjcube.db` | ingest and server: SQLite index path |
| `MJCUBE_AUDIT_LOG` | `data/index/audit.jsonl` | server: audit log path |
| `MJCUBE_HTTP_TOKEN` | unset | HTTP server (required for non-loopback binds), playground, Cursor HTTP entry |
| `MJCUBE_TRANSPORT`, `MJCUBE_HOST`, `MJCUBE_PORT`, `MJCUBE_HTTP_PATH` | `stdio`, `127.0.0.1`, `8000`, `/mcp` | server transport settings |
| `MJCUBE_ALLOWED_HOSTS`, `MJCUBE_ALLOWED_ORIGINS`, `MJCUBE_ALLOW_NO_AUTH` | unset | HTTP hardening (see [`docs/mcp-server.md`](docs/mcp-server.md#configuration)) |
| `MJCUBE_MCP_URL` | `http://127.0.0.1:8000/mcp` | playground: which MCP endpoint to call |

CLI flags win over environment variables. Never commit tokens or `.env` files (`.env` is git-ignored).

## Troubleshooting

- **`py` is not recognized** (Windows): reinstall Python with the py launcher, or use `python` instead of `py -3`.
- **`ensurepip is not available`** (Debian/Ubuntu): `sudo apt install python3-venv` (or `python3.12-venv`), delete `.venv`, and retry.
- **`search` finds nothing, but the document exists**: you are probably searching as `all`, which only sees public documents. Pass the right role, e.g. `principal: "technik"`.
- **`unknown principal '...'`**: the principal is not named in the indexed `acls.json`. Principals are case-sensitive; the error lists the valid ones.
- **`search` and `list_sources` return empty lists**: the index is empty. Run `mjcube-ingest --reset`. The server also prints `mjcube: warning: index ... is empty` on stderr at startup (visible in Cursor's MCP log).
- **`mjcube-ingest: error: --root ... is not a folder`**: relative paths are resolved from your current directory; run from the repo root or pass an absolute path.
- **Smoke test fails after indexing `data/authentic`**: the smoke test expects the Musterfirma sample; re-run `mjcube-ingest --reset`.
- **`database is locked` or ingest seems to have no effect**: stop running MCP servers (including the one Cursor started) before re-indexing, then restart them.
- **`Refusing to bind 0.0.0.0 without MJCUBE_HTTP_TOKEN`**: set the token in the same terminal session before starting the HTTP server.
- **Cursor shows the server as failed**: check that the `command` path in `mcp.json` is absolute and exists (with `\\` on Windows), and that the HTTP server is running and reachable. Cursor's MCP output panel shows the server's stderr.

## Repository layout

- `src/mjcube/` – connectors, pipeline, store, MCP server, CLI
- `data/musterfirma/` – synthetic sample company documents and ACLs (default corpus)
- `data/authentic/` – authentic public Mittelstand/industrial corpus ([`docs/authentic-dataset.md`](docs/authentic-dataset.md))
- `docs/` – architecture, MCP server reference, dataset notes, images
- `scripts/dev.py` – cross-platform task runner (setup, ingest, smoke, servers, playground)
- `scripts/smoke_mcp.py` – end-to-end smoke test (also run in CI)
- `scripts/mcp_test_ui.py` – local developer playground for MCP tools
- `.github/workflows/ci.yml` – CI: install, ingest, smoke test on Ubuntu and Windows for every push and PR

## Team

Maximilian Leukam · Julian Claßen · Julian Mitterer · Jonas Schröder
University of Passau, B.Sc. Artificial Intelligence
