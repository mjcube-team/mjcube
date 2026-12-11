# Authentic test dataset

Public, redistributable company and industrial knowledge under `data/authentic/` for exercising MJCube ingest, ACL filtering, and MCP search — **not** the synthetic Musterfirma sample.

## Contents

| Folder | Role | Origin |
| --- | --- | --- |
| `technik/` | Process and product knowledge | [SMP Schüßler](https://smp-prototypen.de) public knowledge repo + [Machine Schema](https://machineschema.com/) OEM specs |
| `unternehmen/` | Company profile, delivery, sustainability | SMP public `llms.txt` / docs |
| `vertrieb/` | Pricing orientation | Excerpt from SMP `llms-full.txt` |
| `hr/` | Careers | Excerpt from SMP `llms-full.txt` |

`acls.json` in that folder maps the same principals as Musterfirma (`all`, `vertrieb`, `technik`, `hr`, `gf`).

## Ingest

Stop any process that holds `data/index/mjcube.db`, then from the repo root:

```powershell
.\.venv\Scripts\mjcube-ingest --reset --root data\authentic
.\.venv\Scripts\mjcube-mcp-http --host 127.0.0.1 --port 8000
```

Useful smoke queries: `Aluminium-Sandguss`, `Richtpreise`, `FANUC`, `Karriere`.

Back to the synthetic sample:

```powershell
.\.venv\Scripts\mjcube-ingest --reset --root data\musterfirma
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
