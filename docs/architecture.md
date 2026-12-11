# MJCube Architektur (Stufe 1)

Abgeleitet aus der Team-Wissensgrundlage (6.12.2026): MCP + RAG + interner Datenraum.

## Einordnung

MJCube sitzt **innerhalb** des Unternehmens:

1. **Crawler + Konnektoren** lesen Quellen (Stufe 1: Filesystem / Musterfirma).
2. **Interner Datenraum**: Index, Metadaten, Rechte (ACL), Nutzungsregeln.
3. **MCP-Server** als einzige Zugangsschicht für beliebige KI-Hosts.
4. Optional später: EDC-Connector in externe Datenräume (Catena-X / Factory-X).

## Pipeline (PDF §5.1)

| Stufe | Umsetzung jetzt |
| --- | --- |
| 1 Konnektoren | `Connector` Interface + `FilesystemConnector` |
| 2 Extraktion | Plain-Text (Markdown/Txt); später Tika/Docling |
| 3 Normalisierung | Metadaten, PII-Marker, ACL-Übernahme |
| 4 Chunking & Embedding | Chunking + SQLite FTS5 (Vektor/pgvector später) |
| 5 Speicher | `documents` + `acls` + `docs_fts` |
| 6 MCP | Tools `search`, `list_sources`; Resource `kb://document/{id}`; Audit-Log; stdio + Streamable HTTP ([mcp-server.md](mcp-server.md)) |

## Sicherheit (PDF §1.5)

- Nur lesende Tools in Stufe 1
- Rechtefilter serverseitig (nicht dem Modell vertrauen)
- Audit-Log jedes Zugriffs
- Prompt Injection: Dokumente = untrusted input

## Nächste Bausteine

- Microsoft Graph / Google Drive Konnektoren (`list_changes` / Delta)
- pgvector oder hybrides Retrieval
- OAuth / Token→Principal-Mapping für entfernte Hosts (Streamable HTTP mit Shared Token ist da)
- Realistischerer ACL-Resolver (AD-Gruppen)
