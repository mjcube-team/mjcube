from __future__ import annotations

from pathlib import Path

from mjcube.connectors.filesystem import FilesystemConnector
from mjcube.store.sqlite_store import DocumentStore

ROOT = Path(__file__).resolve().parents[2]
MUSTER = ROOT / "data" / "musterfirma"
DB = ROOT / "data" / "index" / "mjcube.db"


def ingest_main() -> None:
    """Ingest Musterfirma (or --root) into the local index."""
    import argparse

    parser = argparse.ArgumentParser(description="MJCube ingest")
    parser.add_argument("--root", type=Path, default=MUSTER)
    parser.add_argument("--db", type=Path, default=DB)
    parser.add_argument("--reset", action="store_true", help="Clear index before ingest")
    args = parser.parse_args()

    connector = FilesystemConnector(args.root)
    store = DocumentStore(args.db)
    if args.reset:
        store.clear()
    count = 0
    for doc in connector.iter_all():
        store.upsert_document(doc)
        count += 1
        print(f"indexed {doc.source_id}")
    store.close()
    print(f"done: {count} documents -> {args.db}")


def mcp_main() -> None:
    from mjcube.mcp_server.server import run as run_mcp

    run_mcp()
