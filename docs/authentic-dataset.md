# Authentic test dataset

Public, redistributable company and industrial knowledge under `data/authentic/` for exercising MJCube ingest, ACL filtering, and MCP search — **not** the synthetic Musterfirma sample (`data/musterfirma/`, the default). Setup steps are in the [README](../README.md); how ingest fits into the pipeline is in [architecture.md](architecture.md).

## Contents

| Folder | Role | Origin |
| --- | --- | --- |
| `technik/` | Process and product knowledge | [SMP Schüßler](https://smp-prototypen.de) public knowledge repo + [Machine Schema](https://machineschema.com/) OEM specs |
| `unternehmen/` | Company profile, delivery, sustainability | SMP public `llms.txt` / docs |
| `vertrieb/` | Pricing orientation | Excerpt from SMP `llms-full.txt` |
| `hr/` | Careers | Excerpt from SMP `llms-full.txt` |

`acls.json` in that folder names the same principals as Musterfirma (`all`, `vertrieb`, `technik`, `hr`, `gf`). The content is public web material, so every document's ACL includes `all` and every principal sees all 15 documents. To test ACL filtering, use the Musterfirma sample (see [ACLs and principals](mcp-server.md#acls-and-principals)).

## Ingest

Stop any process that holds `data/index/mjcube.db` (including an MCP server started by Cursor), then from the repo root:

```powershell
# Windows
.\.venv\Scripts\mjcube-ingest --reset --root data\authentic
.\.venv\Scripts\mjcube-mcp-http --host 127.0.0.1 --port 8000
```

```bash
# macOS / Linux
.venv/bin/mjcube-ingest --reset --root data/authentic
.venv/bin/mjcube-mcp-http --host 127.0.0.1 --port 8000
```

Or on any OS: `python scripts/dev.py ingest --root data/authentic`.

Useful queries to try (in the [playground](../README.md#mcp-tool-playground-local-web-ui) or Cursor): `Aluminium-Sandguss`, `Richtpreise`, `FANUC`, `Karriere`.

Back to the synthetic sample (required before `scripts/smoke_mcp.py`, which searches for a Musterfirma document):

```powershell
.\.venv\Scripts\mjcube-ingest --reset --root data\musterfirma      # Windows
```

```bash
.venv/bin/mjcube-ingest --reset --root data/musterfirma            # macOS / Linux
```

## Sources and licenses

Third-party public content; not authored by the MJCube team. Prefer upstream originals if wording diverges.

### SMP Schüßler Modell- & Prototypenbau

- Site: https://smp-prototypen.de
- Knowledge repo: https://github.com/daniel-heidenau/smp-prototypen-knowledge
- Profiles: https://smp-prototypen.de/llms.txt · https://smp-prototypen.de/llms-full.txt
- Used for: `technik/*` process docs (except `machineschema-*`), `unternehmen/*`, `vertrieb/smp-richtpreise.md`, `hr/smp-karriere.md`
- Note: SMP publishes this material for AI assistants and asks for source attribution. Original source of truth remains smp-prototypen.de.

### Machine Schema

- Site: https://machineschema.com/
- License: **CC BY 4.0**
- Used for: `technik/machineschema-*.md`
- Attribution: Machine Schema — cited OEM/standards-backed industrial specifications. Keep the attribution note at the top of each file when redistributing.
