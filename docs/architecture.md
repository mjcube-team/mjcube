# MJCube architecture (stage 1)

Derived from the team knowledge base (2026-12-06): MCP + RAG + internal data space. For setup see the [README](../README.md); for the MCP interface see [mcp-server.md](mcp-server.md).

## Where MJCube fits

MJCube runs **inside** the company:

1. **Crawler + connectors** read sources (stage 1: filesystem, fed with the Musterfirma sample or the [authentic corpus](authentic-dataset.md)).
2. **Internal data space**: index, metadata, access rights (ACLs), usage rules.
3. **MCP server** as the single access layer for any AI host.
4. Later, optionally: an EDC connector into external data spaces (Catena-X / Factory-X).

## Pipeline (knowledge base §5.1)

| Stage | Current implementation | Code |
| --- | --- | --- |
| 1 Connectors | `Connector` interface + `FilesystemConnector` | `src/mjcube/connectors/` |
| 2 Extraction | Plain text (Markdown/txt); later Tika/Docling | `src/mjcube/connectors/filesystem.py` |
| 3 Normalization | Metadata, PII markers, ACL inheritance | `src/mjcube/pipeline/normalize.py` |
| 4 Chunking & embedding | Chunking + SQLite FTS5 (vectors/pgvector later) | `src/mjcube/pipeline/chunk.py`, `src/mjcube/store/` |
| 5 Storage | Tables `documents` + `acls` + `docs_fts` | `src/mjcube/store/sqlite_store.py` |
| 6 MCP | Tools `search`, `list_sources`; resource `kb://document/{id}`; audit log; stdio + Streamable HTTP ([mcp-server.md](mcp-server.md)) | `src/mjcube/mcp_server/`, `src/mjcube/audit/` |

The CLI entry points (`mjcube-ingest`, `mjcube-mcp`, `mjcube-mcp-http`) live in `src/mjcube/cli.py`.

## Security (knowledge base §1.5)

- Read-only tools only in stage 1
- Rights filtering on the server side (never trust the model)
- Audit log of every access
- Prompt injection: documents are untrusted input

See the [known limitations](mcp-server.md#known-limitations-stage-1) for what is not enforced yet.

## Next building blocks

- Microsoft Graph / Google Drive connectors (`list_changes` / delta)
- pgvector or hybrid retrieval
- OAuth / token-to-principal mapping for remote hosts (Streamable HTTP with a shared token exists)
- A more realistic ACL resolver (AD groups)

Want to pick one up? See [CONTRIBUTING.md](../CONTRIBUTING.md).
