from __future__ import annotations

import os
import threading
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from mjcube.audit.log import AuditLog
from mjcube.store.sqlite_store import DocumentStore, UnknownPrincipalError

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = Path(os.environ.get("MJCUBE_DB", ROOT / "data" / "index" / "mjcube.db"))
DEFAULT_AUDIT = Path(
    os.environ.get("MJCUBE_AUDIT_LOG", ROOT / "data" / "index" / "audit.jsonl")
)

mcp = MCPServer("MJCube")
_store: DocumentStore | None = None
_audit: AuditLog | None = None
# Sync tools run in worker threads; one shared SQLite connection must be serialized.
_lock = threading.Lock()


def _get_store() -> DocumentStore:
    global _store
    if _store is None:
        _store = DocumentStore(DEFAULT_DB)
    return _store


def _get_audit() -> AuditLog:
    global _audit
    if _audit is None:
        _audit = AuditLog(DEFAULT_AUDIT)
    return _audit


@mcp.tool()
def search(query: str, max_results: int = 5, principal: str = "all") -> list[dict]:
    """Search the company knowledge base and return matching passages (ACL-filtered).

    `principal` must be a role named in the index ACLs (e.g. all, technik, vertrieb, hr, gf);
    unknown principals are rejected. "all" sees only public documents.
    """
    detail: dict = {"query": query, "max_results": max_results}
    with _lock:
        try:
            hits = _get_store().search(query, max_results=max_results, principal=principal)
        except UnknownPrincipalError as exc:
            _get_audit().write("search", principal, {**detail, "denied": str(exc)})
            raise ToolError(str(exc)) from exc
        _get_audit().write("search", principal, {**detail, "hits": len(hits)})
    return [
        {
            "doc_id": h.doc_id,
            "title": h.title,
            "snippet": h.snippet,
            "source_id": h.source_id,
            "score": h.score,
        }
        for h in hits
    ]


@mcp.tool()
def list_sources(principal: str = "all") -> list[dict]:
    """List indexed documents the principal is allowed to read (same principals as `search`)."""
    with _lock:
        try:
            rows = _get_store().list_sources(principal=principal)
        except UnknownPrincipalError as exc:
            _get_audit().write("list_sources", principal, {"denied": str(exc)})
            raise ToolError(str(exc)) from exc
        _get_audit().write("list_sources", principal, {"count": len(rows)})
    return rows


@mcp.resource("kb://document/{doc_id}")
def document(doc_id: str) -> str:
    """Return the full text of a public document (resources read as principal "all")."""
    with _lock:
        doc = _get_store().get_document(doc_id, principal="all")
        _get_audit().write("read_document", "all", {"doc_id": doc_id, "ok": bool(doc)})
    if not doc:
        return f"Document not found or access denied: {doc_id}"
    return f"# {doc['title']}\n\nSource: {doc['source_id']}\n\n{doc['text']}"


def run() -> None:
    mcp.run(transport="stdio")
