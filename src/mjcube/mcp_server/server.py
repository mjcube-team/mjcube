from __future__ import annotations

from pathlib import Path

from mcp.server.mcpserver import MCPServer

from mjcube.audit.log import AuditLog
from mjcube.store.sqlite_store import DocumentStore

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "data" / "index" / "mjcube.db"
DEFAULT_AUDIT = ROOT / "data" / "index" / "audit.jsonl"

mcp = MCPServer("MJCube")
_store: DocumentStore | None = None
_audit: AuditLog | None = None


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
def suche(frage: str, max_treffer: int = 5, nutzer: str = "all") -> list[dict]:
    """Durchsucht die Firmen-Wissensbasis und liefert passende Textstellen (ACL-gefiltert)."""
    store = _get_store()
    hits = store.search(frage, max_treffer=max_treffer, principal=nutzer)
    _get_audit().write(
        "suche",
        nutzer,
        {"frage": frage, "max_treffer": max_treffer, "treffer": len(hits)},
    )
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
def list_quellen(nutzer: str = "all") -> list[dict]:
    """Listet indexierte Dokumente, die der Nutzer lesen darf."""
    rows = _get_store().list_sources(principal=nutzer)
    _get_audit().write("list_quellen", nutzer, {"count": len(rows)})
    return rows


@mcp.resource("kb://dokument/{doc_id}")
def dokument(doc_id: str) -> str:
    """Liefert den Volltext eines Dokuments (Demo: principal=all)."""
    doc = _get_store().get_document(doc_id, principal="all")
    _get_audit().write("resource_dokument", "all", {"doc_id": doc_id, "ok": bool(doc)})
    if not doc:
        return f"Dokument nicht gefunden oder keine Berechtigung: {doc_id}"
    return f"# {doc['title']}\n\nQuelle: {doc['source_id']}\n\n{doc['text']}"


def run() -> None:
    mcp.run(transport="stdio")
