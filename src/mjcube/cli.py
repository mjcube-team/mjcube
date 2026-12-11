from __future__ import annotations

import os
import sys
from pathlib import Path

from mjcube.connectors.filesystem import FilesystemConnector
from mjcube.store.sqlite_store import DocumentStore

ROOT = Path(__file__).resolve().parents[2]
MUSTER = ROOT / "data" / "musterfirma"
DB = Path(os.environ.get("MJCUBE_DB", ROOT / "data" / "index" / "mjcube.db"))


def ingest_main() -> None:
    """Ingest Musterfirma (or --root) into the local index."""
    import argparse

    parser = argparse.ArgumentParser(description="MJCube ingest")
    parser.add_argument(
        "--root", type=Path, default=MUSTER, help="Folder to index (default: data/musterfirma)"
    )
    parser.add_argument(
        "--db", type=Path, default=DB, help="SQLite index path (default: $MJCUBE_DB or data/index/mjcube.db)"
    )
    parser.add_argument("--reset", action="store_true", help="Clear index before ingest")
    args = parser.parse_args()

    if not args.root.is_dir():
        parser.error(f"--root {args.root} is not a folder (run from the repo root or pass an absolute path)")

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


def _csv(value: str | None) -> list[str]:
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def _warn_if_index_empty() -> None:
    from mjcube.mcp_server.server import DEFAULT_DB

    # stdout carries the stdio MCP protocol, so diagnostics must go to stderr.
    store = DocumentStore(DEFAULT_DB)
    try:
        empty = not store.list_sources()
    finally:
        store.close()
    if empty:
        print(
            f"mjcube: warning: index {DEFAULT_DB} is empty; "
            "tools will return no results. Run `mjcube-ingest --reset` first.",
            file=sys.stderr,
        )


def mcp_main(default_transport: str | None = None) -> None:
    """Run the MCP server over stdio (default) or Streamable HTTP."""
    import argparse

    env = os.environ
    parser = argparse.ArgumentParser(description="MJCube MCP server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "http"],
        default=default_transport or env.get("MJCUBE_TRANSPORT", "stdio"),
    )
    parser.add_argument("--host", default=env.get("MJCUBE_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(env.get("MJCUBE_PORT", "8000")))
    parser.add_argument("--path", default=env.get("MJCUBE_HTTP_PATH", "/mcp"))
    parser.add_argument(
        "--allowed-hosts",
        default=env.get("MJCUBE_ALLOWED_HOSTS"),
        help="Comma-separated Host header allowlist (e.g. 'mjcube.lan:*'); enables DNS-rebinding protection",
    )
    parser.add_argument(
        "--allowed-origins",
        default=env.get("MJCUBE_ALLOWED_ORIGINS"),
        help="Comma-separated Origin allowlist, used together with --allowed-hosts",
    )
    parser.add_argument(
        "--allow-no-auth",
        action="store_true",
        default=env.get("MJCUBE_ALLOW_NO_AUTH") == "1",
        help="Allow binding a non-loopback host without MJCUBE_HTTP_TOKEN",
    )
    args = parser.parse_args()
    _warn_if_index_empty()

    if args.transport == "stdio":
        from mjcube.mcp_server.server import run as run_stdio

        run_stdio()
        return

    from mjcube.mcp_server.http_app import HttpConfig, run_http

    run_http(
        HttpConfig(
            host=args.host,
            port=args.port,
            path=args.path,
            token=env.get("MJCUBE_HTTP_TOKEN") or None,
            allowed_hosts=_csv(args.allowed_hosts),
            allowed_origins=_csv(args.allowed_origins),
            allow_no_auth=args.allow_no_auth,
        )
    )


def mcp_http_main() -> None:
    mcp_main(default_transport="http")
