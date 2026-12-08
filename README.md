# MJCube

Interner **Datenraum** für den deutschen Mittelstand: ein Crawler liest Firmendaten ein, baut Index + Metadaten + Rechte auf, und stellt sie über einen **MCP-Server** beliebigen KI-Hosts bereit (Cursor, Claude, Copilot, …).

Quelle der Architektur: Team-Wissensgrundlage Stufe 1 (*MCP, RAG und Datenräume*, 6.12.2026).

## Architektur (Stufe 1)

```
Quellen → Konnektoren → Extraktion → Normalisierung (+ ACL)
       → Chunking / Index (FTS) → Speicher
       → MCP-Server (suche, Dokument-Ressourcen, Audit)
```

Stufe 1 liefert absichtlich eine **schlanke Basis**:

- Filesystem-Konnektor (Musterfirma)
- SQLite-Volltextsuche (FTS5) als RAG-Ersatz ohne schwere Embedding-Deps
- Lesende MCP-Tools + Ressourcen, Rechtefilter, Audit-Log
- Synthetische Testdaten „Musterfirma GmbH“

Optional später: Graph/Drive/ERP-Konnektoren, pgvector, Streamable HTTP + OAuth, EDC-Connector.

## Schnellstart (Windows)

```powershell
cd C:\Users\maxil\Documents\MjCube
py -3 -m venv .venv
.\.venv\Scripts\pip install -e .
.\.venv\Scripts\mjcube-ingest
.\.venv\Scripts\mjcube-mcp
```

## Cursor MCP

In `%USERPROFILE%\.cursor\mcp.json`:

```json
{
  "mcpServers": {
    "mjcube": {
      "command": "cmd",
      "args": [
        "/c",
        "C:\\Users\\maxil\\Documents\\MjCube\\.venv\\Scripts\\mjcube-mcp.exe"
      ]
    }
  }
}
```

Danach: Cursor → Settings → MCP → `mjcube` aktivieren.

## MCP-Tools

| Tool / Ressource | Zweck |
| --- | --- |
| `suche(frage, max_treffer?, nutzer?)` | RAG-ähnliche Suche über den Index, ACL-gefiltert |
| `kb://dokument/{doc_id}` | Volltext eines Dokuments |
| `list_quellen` | Indexierte Quellen auflisten |

Nur **lesende** Aktionen (Prompt-Injection-Risiko begrenzen).

## Repo-Layout

- `src/mjcube/` – Konnektoren, Pipeline, Store, MCP-Server
- `data/musterfirma/` – synthetische Firmendokumente
- `docs/architecture.md` – Architekturkurzfassung
- `scripts/` – Hilfsskripte

## Team

Maximilian Leukam · Julian Claßen · Julian Mitterer · Jonas Schröder  
Universität Passau, B.Sc. Artificial Intelligence
