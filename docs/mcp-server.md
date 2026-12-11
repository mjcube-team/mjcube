# MJCube MCP server

The MCP server exposes the MJCube index to AI hosts (Cursor, Claude, Copilot, …) over two transports:

| Transport | Use case | Start command |
| --- | --- | --- |
| stdio (default) | Local, one host process per user | `mjcube-mcp` |
| Streamable HTTP | Shared server for the team / remote hosts | `mjcube-mcp-http` (= `mjcube-mcp --transport http`) |

Both transports serve the same tools and resources.

## Tools and resources

| Name | Kind | Arguments | Purpose |
| --- | --- | --- | --- |
| `search` | tool | `query: str`, `max_results: int = 5`, `principal: str = "all"` | Full-text search over the index, ACL-filtered |
| `list_sources` | tool | `principal: str = "all"` | List indexed documents the principal may read |
| `kb://document/{doc_id}` | resource | – | Full text of one document |

All tools are read-only. Every call is written to the audit log.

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
| – | `MJCUBE_DB` | `data/index/mjcube.db` | SQLite index path |
| – | `MJCUBE_AUDIT_LOG` | `data/index/audit.jsonl` | Audit log path |

The token is only read from the environment so it does not show up in process listings.
On loopback (`127.0.0.1`, `localhost`, `::1`) DNS-rebinding protection is enabled automatically.

## Running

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

Generate a token, e.g. `python -c "import secrets; print(secrets.token_urlsafe(32))"`, and share it out of band.
For access over the internet, put the server behind a TLS-terminating reverse proxy (Caddy, nginx) or a VPN such as Tailscale; the server itself speaks plain HTTP.

## Connecting clients

### Cursor – HTTP

`%USERPROFILE%\.cursor\mcp.json` (or `.cursor/mcp.json` in a project):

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
      "command": "C:\\path\\to\\mjcube\\.venv\\Scripts\\mjcube-mcp.exe"
    }
  }
}
```

### Other clients

Any MCP client with Streamable HTTP support connects to `http://<server-host>:<port>/mcp` and sends `Authorization: Bearer <token>`. For a quick check, use the MCP Inspector: `npx @modelcontextprotocol/inspector`, transport "Streamable HTTP".

## Smoke test

```powershell
.\.venv\Scripts\python scripts\smoke_mcp.py
```

Starts the server over stdio and over HTTP (with a token), checks that an unauthenticated HTTP request gets `401`, and calls `search` and `list_sources` on both.

## Known limitations (stage 1)

- `principal` is supplied by the caller, so ACL filtering is advisory, not enforced per user. Mapping tokens/OAuth identities to principals is the next step.
- One shared token for all users; no per-user revocation.
- The document resource always reads as principal `all`.
