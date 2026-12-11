"""End-to-end smoke test for the MJCube MCP server over stdio and Streamable HTTP.

Requires an ingested index (`mjcube-ingest --reset`). Usage: python scripts/smoke_mcp.py
"""

from __future__ import annotations

import asyncio
import os
import socket
import subprocess
import sys
import time

import httpx2
from mcp import Client, StdioServerParameters
from mcp.client.streamable_http import streamable_http_client

SERVER_ARGS = ["-c", "from mjcube.cli import mcp_main; mcp_main()"]
TOKEN = "smoke-test-token"
EXPECTED_TOOLS = {"search", "list_sources"}


async def exercise(client: Client, label: str) -> None:
    tools = {t.name for t in (await client.list_tools()).tools}
    assert EXPECTED_TOOLS <= tools, f"{label}: tools={tools}"
    result = await client.call_tool(
        "search", {"query": "Hydraulikpumpe", "principal": "technik"}
    )
    assert not result.is_error, f"{label}: {result}"
    text = str(result.structured_content or result.content)
    assert "hydraulik" in text.lower(), f"{label}: {text}"
    sources = await client.call_tool("list_sources", {"principal": "all"})
    assert not sources.is_error, f"{label}: {sources}"
    print(f"[{label}] ok: tools={sorted(tools)}")

    technik = await client.call_tool("list_sources", {"principal": "technik"})
    technik_text = str(technik.structured_content or technik.content)
    assert not technik.is_error and "produkt_hydraulik" in technik_text, f"{label}: {technik_text}"
    assert "gehaltspolitik" not in technik_text, f"{label}: technik sees HR data: {technik_text}"
    hr = await client.call_tool("list_sources", {"principal": "hr"})
    assert "gehaltspolitik" in str(hr.structured_content or hr.content), f"{label}: {hr}"
    unknown = await client.call_tool("list_sources", {"principal": "nobody"})
    assert unknown.is_error, f"{label}: unknown principal was not rejected: {unknown}"
    print(f"[{label}] ok: ACLs (technik/hr filtered, unknown principal rejected)")


async def smoke_stdio() -> None:
    params = StdioServerParameters(
        command=sys.executable, args=[*SERVER_ARGS, "--transport", "stdio"]
    )
    async with Client(params) as client:
        await exercise(client, "stdio")


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for_port(port: int, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.2)
    raise TimeoutError(f"HTTP server did not start on port {port}")


async def smoke_http() -> None:
    port = _free_port()
    env = {**os.environ, "MJCUBE_HTTP_TOKEN": TOKEN}
    proc = subprocess.Popen(
        [sys.executable, *SERVER_ARGS, "--transport", "http", "--port", str(port)],
        env=env,
    )
    try:
        _wait_for_port(port)
        url = f"http://127.0.0.1:{port}/mcp"

        async with httpx2.AsyncClient() as anon:
            resp = await anon.post(url, json={})
            assert resp.status_code == 401, f"expected 401 without token, got {resp.status_code}"
        print("[http] ok: request without token rejected (401)")

        headers = {"Authorization": f"Bearer {TOKEN}"}
        async with httpx2.AsyncClient(headers=headers) as http:
            async with Client(streamable_http_client(url, http_client=http)) as client:
                await exercise(client, "http")
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def _require_index() -> None:
    from mjcube.mcp_server.server import DEFAULT_DB
    from mjcube.store.sqlite_store import DocumentStore

    if DEFAULT_DB.exists():
        store = DocumentStore(DEFAULT_DB)
        try:
            if store.list_sources():
                return
        finally:
            store.close()
    sys.exit(
        f"smoke: index {DEFAULT_DB} is missing or empty. "
        "Run `mjcube-ingest --reset` (Musterfirma sample) first."
    )


async def main() -> None:
    _require_index()
    await smoke_stdio()
    await smoke_http()
    print("all smoke tests passed")


if __name__ == "__main__":
    asyncio.run(main())
