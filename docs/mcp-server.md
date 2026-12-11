# MJCube MCP server

The MCP server exposes the MJCube index to AI hosts (Cursor, Claude, Copilot, …) over two transports:

| Transport | Use case | Start command |
| --- | --- | --- |
| stdio (default) | Local, one host process per user | `mjcube-mcp` |
| Streamable HTTP | Shared server for the team / remote hosts | `mjcube-mcp-http` (= `mjcube-mcp --transport http`) |

Both transports serve the same tools and resources. New here? Start with the [README](../README.md) for setup; the pipeline behind the server is described in [architecture.md](architecture.md).

## Tools and resources

| Name | Kind | Arguments | Purpose |
| --- | --- | --- | --- |
| `search` | tool | `query: str`, `max_results: int = 5`, `principal: str = "all"` | Full-text search over the index, ACL-filtered |
| `list_sources` | tool | `principal: str = "all"` | List indexed documents the principal may read |
| `kb://document/{doc_id}` | resource | – | Full text of one document |

All tools are read-only. Every call is written to the audit log, including calls rejected because of an unknown principal.

## ACLs and principals

Each corpus folder has an `acls.json` that maps a file path, a top-level folder, or `*` (default) to the principals allowed to read it. File entries win over folder entries, and folder entries win over `*`. The store applies these rules on the server side:

- A principal can read a document if the document's ACL lists that principal, or lists `all`. So `all` in an ACL means "public to every principal".
- The principal `all` itself sees only public documents.
- There is no superuser or bypass. `gf` (Geschäftsführung) sees a document only because the sample `acls.json` files list `gf` everywhere.
- Valid principals are the ones named in the indexed ACLs, plus `all`. Anything else, including different capitalization (`Technik`), is rejected with `unknown principal '...'; known principals in this index: ...`.

What the two corpora give each role:

| Principal | Musterfirma (`data/musterfirma`) | Authentic corpus (`data/authentic`) |
| --- | --- | --- |
| `all` | `README.md` only | everything (public web content) |
| `technik` | `README.md`, `technik/*` | everything |
| `vertrieb` | `README.md`, `vertrieb/*` | everything |
| `hr` | `README.md`, `hr/*` (incl. `gehaltspolitik.md`) | everything |
| `gf` | everything | everything |

Use Musterfirma to test ACL filtering. In the authentic corpus every document is public.

## Configuration

Every option can be set via CLI flag or environment variable (flag wins).

| Flag | Env var | Default | Meaning |
| --- | --- | --- | --- |
| `--transport` | `MJCUBE_TRANSPORT` | `stdio` | `stdio` or `http` |
| `--host` | `MJCUBE_HOST` | `127.0.0.1` | HTTP bind address (`0.0.0.0` for LAN access) |
| `--port` | `MJCUBE_PORT` | `8000` | HTTP port |
| `--path` | `MJCUBE_HTTP_PATH` | `/mcp` | HTTP endpoint path |
| – | `MJCUBE_HTTP_TOKEN` | unset | Shared bearer token; required when binding a non-loopback host |
| `--allowed-hosts` | `MJCUBE_ALLOWED_HOSTS` | unset | Comma-separated `Host` allowlist, e.g. `mjcube.lan:*,192.168.1.20:*`; enables DNS-rebinding protection |
| `--allowed-origins` | `MJCUBE_ALLOWED_ORIGINS` | unset | Comma-separated `Origin` allowlist (with `--allowed-hosts`) |
| `--allow-no-auth` | `MJCUBE_ALLOW_NO_AUTH=1` | off | Permit a non-loopback bind without token (trusted networks only) |
| – | `MJCUBE_DB` | `data/index/mjcube.db` | SQLite index path (also the default for `mjcube-ingest --db`) |
| – | `MJCUBE_AUDIT_LOG` | `data/index/audit.jsonl` | Audit log path |
| `--mcp-url` (playground) | `MJCUBE_MCP_URL` | `http://127.0.0.1:8000/mcp` | Endpoint used by `scripts/mcp_test_ui.py` |

The token is only read from the environment so it does not show up in process listings.
On loopback (`127.0.0.1`, `localhost`, `::1`) DNS-rebinding protection is enabled automatically.

At startup the server prints a warning to stderr if the index is empty.

## Running

Windows (PowerShell):

```powershell
.\.venv\Scripts\mjcube-ingest --reset

# stdio (local)
.\.venv\Scripts\mjcube-mcp

# HTTP, local only
.\.venv\Scripts\mjcube-mcp-http --port 8000

# HTTP, reachable by the team on the LAN
$env:MJCUBE_HTTP_TOKEN = "<long random secret>"
.\.venv\Scripts\mjcube-mcp-http --host 0.0.0.0 --port 8000
```

macOS / Linux:

```bash
.venv/bin/mjcube-ingest --reset

# stdio (local)
.venv/bin/mjcube-mcp

# HTTP, local only
.venv/bin/mjcube-mcp-http --port 8000

# HTTP, reachable by the team on the LAN
export MJCUBE_HTTP_TOKEN="<long random secret>"
.venv/bin/mjcube-mcp-http --host 0.0.0.0 --port 8000
```

`python scripts/dev.py stdio|http [flags]` runs the same servers on any OS.

Generate a token, e.g. `python -c "import secrets; print(secrets.token_urlsafe(32))"`, and share it out of band.
For access over the internet, put the server behind a TLS-terminating reverse proxy (Caddy, nginx) or a VPN such as Tailscale; the server itself speaks plain HTTP.

## Connecting clients

### Cursor – HTTP

`%USERPROFILE%\.cursor\mcp.json` on Windows, `~/.cursor/mcp.json` on macOS/Linux (or `.cursor/mcp.json` in a project):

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

Set `MJCUBE_HTTP_TOKEN` in the client's environment, or paste the token instead of `${env:…}` (do not commit it).

### Cursor – stdio

```json
{
  "mcpServers": {
    "mjcube": {
      "command": "C:\\Users\\<you>\\mj\\mjcube\\.venv\\Scripts\\mjcube-mcp.exe"
    }
  }
}
```

On macOS/Linux use the absolute path to `.venv/bin/mjcube-mcp`, e.g. `"/Users/<you>/mj/mjcube/.venv/bin/mjcube-mcp"`. Add `"env": { "MJCUBE_DB": "..." }` to use a non-default index.

### Other clients

Any MCP client with Streamable HTTP support connects to `http://<server-host>:<port>/mcp` and sends `Authorization: Bearer <token>`. For a quick check, use the MCP Inspector: `npx @modelcontextprotocol/inspector`, transport "Streamable HTTP".

## Smoke test

```powershell
.\.venv\Scripts\python scripts\smoke_mcp.py      # Windows
```

```bash
.venv/bin/python scripts/smoke_mcp.py            # macOS / Linux
```

Requires the Musterfirma index (`mjcube-ingest --reset`); `python scripts/dev.py smoke` does both steps. Starts the server over stdio and over HTTP (with a token), checks that an unauthenticated HTTP request gets `401`, calls `search` and `list_sources` on both, and checks the ACLs (`technik` must not see `hr/gehaltspolitik.md`, `hr` must, and an unknown principal must be rejected).

## Known limitations (stage 1)

- `principal` is supplied by the caller, so ACL filtering is advisory, not enforced per user: any client can pass `principal: "gf"` and read everything `gf` may read, including HR data. Mapping tokens/OAuth identities to principals is the next step.
- One shared token for all users; no per-user revocation.
- The document resource always reads as principal `all`, so it only returns public documents. Use `search` with a principal for role-restricted content.
