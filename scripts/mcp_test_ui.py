"""Developer playground for MJCube MCP over Streamable HTTP.

Usage:
  .\\.venv\\Scripts\\python.exe scripts\\mcp_test_ui.py
  open http://127.0.0.1:8765
"""

from __future__ import annotations

import argparse
import json
import os
import time
from typing import Any
from urllib.parse import urlsplit

import httpx2
import uvicorn
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

DEFAULT_MCP = os.environ.get("MJCUBE_MCP_URL", "http://127.0.0.1:8000/mcp")
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}

PAGE = r"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>MJCube MCP Playground</title>
  <style>
    :root {
      --bg: #0b0d10;
      --panel: #12161c;
      --panel-2: #171c24;
      --ink: #d7dee8;
      --muted: #7f8b9a;
      --line: #273041;
      --accent: #2f9e6c;
      --accent-dim: #1a3d2d;
      --danger: #c45c4a;
      --warn: #c9a227;
      --mono: "Cascadia Code", "JetBrains Mono", ui-monospace, Consolas, monospace;
      --sans: "IBM Plex Sans", "Segoe UI", system-ui, sans-serif;
    }
    * { box-sizing: border-box; }
    html, body { height: 100%; margin: 0; }
    body {
      font-family: var(--sans);
      color: var(--ink);
      background: var(--bg);
      display: flex;
      flex-direction: column;
      min-height: 100vh;
    }
    header {
      display: flex;
      gap: 0.75rem;
      align-items: center;
      flex-wrap: wrap;
      padding: 0.65rem 0.9rem;
      border-bottom: 1px solid var(--line);
      background: var(--panel);
    }
    header .brand {
      font-family: var(--mono);
      font-size: 0.85rem;
      font-weight: 650;
      letter-spacing: 0.02em;
      white-space: nowrap;
    }
    header .brand span { color: var(--accent); }
    header label {
      font-size: 0.7rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-right: 0.35rem;
    }
    header .field {
      display: flex;
      align-items: center;
      flex: 1;
      min-width: 280px;
    }
    input, textarea, select, button {
      font: inherit;
      color: var(--ink);
      background: #0a0c0f;
      border: 1px solid var(--line);
      border-radius: 6px;
    }
    input, select {
      padding: 0.4rem 0.55rem;
      font-family: var(--mono);
      font-size: 0.8rem;
    }
    header input { flex: 1; width: 100%; }
    button {
      padding: 0.4rem 0.7rem;
      cursor: pointer;
      font-size: 0.8rem;
      font-weight: 600;
    }
    button.primary {
      background: var(--accent);
      border-color: var(--accent);
      color: #04150e;
    }
    button.ghost { background: transparent; }
    button:disabled { opacity: 0.5; cursor: wait; }
    .layout {
      flex: 1;
      display: grid;
      grid-template-columns: 240px 1fr 1fr;
      min-height: 0;
    }
    @media (max-width: 980px) {
      .layout { grid-template-columns: 1fr; }
    }
    .col {
      border-right: 1px solid var(--line);
      display: flex;
      flex-direction: column;
      min-height: 0;
      background: var(--panel);
    }
    .col:last-child { border-right: 0; }
    .col-h {
      padding: 0.55rem 0.75rem;
      border-bottom: 1px solid var(--line);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      font-family: var(--mono);
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--muted);
      background: var(--panel-2);
    }
    .tools {
      overflow: auto;
      padding: 0.35rem;
    }
    .tool {
      width: 100%;
      text-align: left;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 6px;
      padding: 0.55rem 0.6rem;
      margin-bottom: 0.25rem;
      font-family: var(--mono);
      font-size: 0.8rem;
    }
    .tool:hover { border-color: var(--line); background: #0e1218; }
    .tool.active {
      border-color: color-mix(in srgb, var(--accent) 55%, var(--line));
      background: var(--accent-dim);
    }
    .tool .desc {
      display: block;
      margin-top: 0.25rem;
      color: var(--muted);
      font-family: var(--sans);
      font-size: 0.72rem;
      font-weight: 400;
      line-height: 1.35;
      white-space: normal;
    }
    .editor-wrap, .out-wrap {
      flex: 1;
      display: flex;
      flex-direction: column;
      min-height: 0;
    }
    .tabs {
      display: flex;
      gap: 0;
      border-bottom: 1px solid var(--line);
      background: var(--panel-2);
    }
    .tabs button {
      border: 0;
      border-radius: 0;
      border-bottom: 2px solid transparent;
      background: transparent;
      color: var(--muted);
      padding: 0.5rem 0.75rem;
      font-family: var(--mono);
      font-size: 0.72rem;
    }
    .tabs button.on {
      color: var(--ink);
      border-bottom-color: var(--accent);
    }
    textarea {
      flex: 1;
      width: 100%;
      resize: none;
      border: 0;
      border-radius: 0;
      padding: 0.75rem;
      font-family: var(--mono);
      font-size: 0.8rem;
      line-height: 1.45;
      outline: none;
      background: #0a0c0f;
    }
    pre {
      flex: 1;
      margin: 0;
      padding: 0.75rem;
      overflow: auto;
      font-family: var(--mono);
      font-size: 0.78rem;
      line-height: 1.45;
      white-space: pre-wrap;
      word-break: break-word;
      background: #0a0c0f;
    }
    .meta {
      padding: 0.4rem 0.75rem;
      border-top: 1px solid var(--line);
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--muted);
      display: flex;
      gap: 1rem;
      flex-wrap: wrap;
      background: var(--panel-2);
    }
    .meta .ok { color: var(--accent); }
    .meta .err { color: var(--danger); }
    .hint {
      padding: 0.55rem 0.75rem;
      border-top: 1px solid var(--line);
      color: var(--muted);
      font-size: 0.75rem;
    }
    .hint kbd {
      font-family: var(--mono);
      border: 1px solid var(--line);
      border-bottom-width: 2px;
      border-radius: 4px;
      padding: 0.05rem 0.3rem;
      font-size: 0.7rem;
    }
    .schema {
      display: none;
      flex: 1;
      overflow: auto;
      margin: 0;
      padding: 0.75rem;
      font-family: var(--mono);
      font-size: 0.75rem;
      line-height: 1.4;
      white-space: pre-wrap;
      background: #0a0c0f;
    }
    .schema.on { display: block; }
    #args.on, #snippet.on { display: block; }
    #args, #snippet { display: none; }
    #snippet { color: var(--muted); }
  </style>
</head>
<body>
  <header>
    <div class="brand">MJCube <span>MCP</span> playground</div>
    <div class="field">
      <label for="mcpUrl">endpoint</label>
      <input id="mcpUrl" spellcheck="false" />
    </div>
    <button class="ghost" id="reloadBtn" type="button">reload tools</button>
    <button class="primary" id="runBtn" type="button">run tool</button>
  </header>

  <div class="layout">
    <section class="col">
      <div class="col-h">
        <span>tools</span>
        <span id="toolCount">—</span>
      </div>
      <div class="tools" id="toolList"></div>
    </section>

    <section class="col">
      <div class="col-h">
        <span id="selectedName">request</span>
        <span>args / schema</span>
      </div>
      <div class="tabs">
        <button type="button" class="on" data-pane="args">arguments.json</button>
        <button type="button" data-pane="schema">inputSchema</button>
        <button type="button" data-pane="snippet">client snippet</button>
      </div>
      <div class="editor-wrap">
        <textarea id="args" class="on" spellcheck="false"></textarea>
        <pre id="schema" class="schema"></pre>
        <pre id="snippet" class="schema"></pre>
      </div>
      <div class="hint">Tool auswählen, Args editieren, <kbd>Ctrl</kbd>+<kbd>Enter</kbd> ausführen.</div>
    </section>

    <section class="col">
      <div class="col-h">
        <span>response</span>
        <span id="latency">—</span>
      </div>
      <div class="out-wrap">
        <pre id="out">// tools laden …</pre>
      </div>
      <div class="meta" id="meta">
        <span>idle</span>
      </div>
    </section>
  </div>

  <script>
    const state = {
      mcpUrl: __MCP_URL__,
      tools: [],
      selected: null,
      pane: "args",
    };

    const el = {
      mcpUrl: document.getElementById("mcpUrl"),
      toolList: document.getElementById("toolList"),
      toolCount: document.getElementById("toolCount"),
      selectedName: document.getElementById("selectedName"),
      args: document.getElementById("args"),
      schema: document.getElementById("schema"),
      snippet: document.getElementById("snippet"),
      out: document.getElementById("out"),
      meta: document.getElementById("meta"),
      latency: document.getElementById("latency"),
      runBtn: document.getElementById("runBtn"),
      reloadBtn: document.getElementById("reloadBtn"),
    };

    el.mcpUrl.value = state.mcpUrl;

    function pretty(v) {
      return JSON.stringify(v, null, 2);
    }

    function defaultsFromSchema(schema) {
      const out = {};
      const props = (schema && schema.properties) || {};
      const required = new Set((schema && schema.required) || []);
      for (const [key, def] of Object.entries(props)) {
        if (Object.prototype.hasOwnProperty.call(def, "default")) {
          out[key] = def.default;
        } else if (required.has(key)) {
          if (def.type === "integer" || def.type === "number") out[key] = 0;
          else if (def.type === "boolean") out[key] = false;
          else if (def.type === "array") out[key] = [];
          else if (def.type === "object") out[key] = {};
          else out[key] = key === "query" ? "Hydraulikpumpe" : "";
        }
      }
      if (required.has("query") && !out.query) out.query = "Hydraulikpumpe";
      return out;
    }

    function setPane(name) {
      state.pane = name;
      document.querySelectorAll(".tabs button").forEach((b) => {
        b.classList.toggle("on", b.dataset.pane === name);
      });
      el.args.classList.toggle("on", name === "args");
      el.schema.classList.toggle("on", name === "schema");
      el.snippet.classList.toggle("on", name === "snippet");
    }

    document.querySelectorAll(".tabs button").forEach((b) => {
      b.addEventListener("click", () => setPane(b.dataset.pane));
    });

    function selectTool(name) {
      const tool = state.tools.find((t) => t.name === name);
      if (!tool) return;
      state.selected = tool;
      el.selectedName.textContent = tool.name;
      el.schema.textContent = pretty(tool.inputSchema || {});
      el.args.value = pretty(defaultsFromSchema(tool.inputSchema));
      const sampleArgs = defaultsFromSchema(tool.inputSchema);
      const payload = {
        mcp_url: el.mcpUrl.value,
        tool: tool.name,
        arguments: sampleArgs,
      };
      el.snippet.textContent =
        "# Python (mcp client)\n" +
        "from mcp import Client\n" +
        "from mcp.client.streamable_http import streamable_http_client\n\n" +
        "async with Client(streamable_http_client(" + JSON.stringify(el.mcpUrl.value) + ")) as c:\n" +
        "    result = await c.call_tool(" + JSON.stringify(tool.name) + ", " +
        pretty(sampleArgs).replace(/\n/g, "\n    ") + ")\n\n" +
        "# playground proxy\n" +
        "curl -s http://127.0.0.1:8765/api/call -H \"content-type: application/json\" -d " +
        JSON.stringify(JSON.stringify(payload));
      [...el.toolList.querySelectorAll(".tool")].forEach((b) => {
        b.classList.toggle("active", b.dataset.name === name);
      });
      setPane("args");
    }

    function renderTools() {
      el.toolList.innerHTML = "";
      el.toolCount.textContent = String(state.tools.length);
      for (const t of state.tools) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "tool" + (state.selected && state.selected.name === t.name ? " active" : "");
        b.dataset.name = t.name;
        b.innerHTML = t.name + '<span class="desc"></span>';
        b.querySelector(".desc").textContent = t.description || "";
        b.addEventListener("click", () => selectTool(t.name));
        el.toolList.appendChild(b);
      }
    }

    async function api(path, body) {
      const res = await fetch(path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body || {}),
      });
      const data = await res.json();
      return { ok: res.ok, status: res.status, data };
    }

    async function reloadTools() {
      el.meta.innerHTML = "<span>list_tools …</span>";
      el.reloadBtn.disabled = true;
      const t0 = performance.now();
      try {
        const { ok, status, data } = await api("/api/tools", { mcp_url: el.mcpUrl.value });
        const ms = Math.round(performance.now() - t0);
        el.latency.textContent = ms + " ms";
        if (!ok) throw new Error(data.error || ("HTTP " + status));
        state.tools = data.tools || [];
        renderTools();
        el.out.textContent = pretty(data);
        el.meta.innerHTML = '<span class="ok">ok</span><span>list_tools</span><span>' + state.tools.length + ' tools</span>';
        if (state.tools.length) {
          const keep = state.selected && state.tools.find((t) => t.name === state.selected.name);
          selectTool(keep ? keep.name : state.tools[0].name);
        }
      } catch (e) {
        el.meta.innerHTML = '<span class="err">error</span><span>' + String(e) + "</span>";
        el.out.textContent = String(e);
      } finally {
        el.reloadBtn.disabled = false;
      }
    }

    async function runTool() {
      if (!state.selected) return;
      let args;
      try {
        args = JSON.parse(el.args.value || "{}");
      } catch (e) {
        el.meta.innerHTML = '<span class="err">invalid JSON</span>';
        return;
      }
      el.runBtn.disabled = true;
      el.meta.innerHTML = "<span>call_tool …</span>";
      const t0 = performance.now();
      try {
        const { ok, status, data } = await api("/api/call", {
          mcp_url: el.mcpUrl.value,
          tool: state.selected.name,
          arguments: args,
        });
        const ms = Math.round(performance.now() - t0);
        el.latency.textContent = ms + " ms";
        el.out.textContent = pretty(data);
        if (!ok || data.error) {
          el.meta.innerHTML = '<span class="err">error</span><span>' + state.selected.name + "</span><span>HTTP " + status + "</span>";
        } else {
          el.meta.innerHTML = '<span class="ok">ok</span><span>' + state.selected.name + "</span><span>" + ms + " ms</span>";
        }
        // refresh snippet with current args
        el.snippet.textContent = el.snippet.textContent; // keep
      } catch (e) {
        el.meta.innerHTML = '<span class="err">error</span><span>' + String(e) + "</span>";
        el.out.textContent = String(e);
      } finally {
        el.runBtn.disabled = false;
      }
    }

    el.reloadBtn.addEventListener("click", reloadTools);
    el.runBtn.addEventListener("click", runTool);
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        runTool();
      }
    });

    reloadTools();
  </script>
</body>
</html>
"""


def _token_headers(mcp_url: str, default_mcp_url: str) -> dict[str, str] | None:
    # The token belongs to the configured server only; never send it to a URL from a request.
    token = os.environ.get("MJCUBE_HTTP_TOKEN")
    if not token or mcp_url != default_mcp_url:
        return None
    return {"Authorization": f"Bearer {token}"}


def _is_loopback_url(url: str) -> bool:
    parts = urlsplit(url)
    return parts.scheme in ("http", "https") and parts.hostname in LOOPBACK_HOSTS


def _target_url(body: dict[str, Any], default_mcp_url: str) -> str | None:
    """MCP endpoint for this request: the configured one, or another loopback endpoint."""
    mcp_url = str(body.get("mcp_url") or default_mcp_url)
    if mcp_url == default_mcp_url or _is_loopback_url(mcp_url):
        return mcp_url
    return None


def _reject_untrusted(request: Request, allowed_hosts: set[str]) -> JSONResponse | None:
    """Block cross-site and DNS-rebinding requests that could drive the proxy."""
    content_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if content_type != "application/json":
        # Browsers send text/plain cross-site without a CORS preflight; JSON forces one.
        return JSONResponse({"error": "Content-Type must be application/json"}, status_code=415)
    host = request.headers.get("host", "")
    if host not in allowed_hosts:
        return JSONResponse({"error": f"Host {host!r} not allowed"}, status_code=403)
    origin = request.headers.get("origin")
    if origin is not None and origin != f"http://{host}":
        return JSONResponse({"error": f"Origin {origin!r} not allowed"}, status_code=403)
    return None


def _tool_dict(t: Any) -> dict[str, Any]:
    schema = getattr(t, "inputSchema", None)
    if schema is None:
        schema = getattr(t, "input_schema", None)
    if hasattr(schema, "model_dump"):
        schema = schema.model_dump()
    return {
        "name": t.name,
        "description": t.description,
        "inputSchema": schema or {},
    }


async def _with_client(mcp_url: str, default_mcp_url: str, fn):  # type: ignore[no-untyped-def]
    headers = _token_headers(mcp_url, default_mcp_url)
    async with httpx2.AsyncClient(headers=headers, timeout=60.0) as http:
        async with Client(streamable_http_client(mcp_url, http_client=http)) as client:
            return await fn(client)


def build_app(default_mcp_url: str, port: int = 8765) -> Starlette:
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}"}

    async def parse(request: Request) -> tuple[dict[str, Any], str] | JSONResponse:
        rejected = _reject_untrusted(request, allowed_hosts)
        if rejected:
            return rejected
        try:
            body = await request.json()
        except ValueError:
            return JSONResponse({"error": "invalid JSON body"}, status_code=400)
        if not isinstance(body, dict):
            return JSONResponse({"error": "JSON body must be an object"}, status_code=400)
        mcp_url = _target_url(body, default_mcp_url)
        if mcp_url is None:
            return JSONResponse(
                {
                    "error": "mcp_url must be the configured endpoint or a loopback URL; "
                    "restart the playground with --mcp-url to target another server"
                },
                status_code=403,
            )
        return body, mcp_url

    async def home(_: Request) -> HTMLResponse:
        html = PAGE.replace("__MCP_URL__", json.dumps(default_mcp_url))
        return HTMLResponse(html)

    async def api_tools(request: Request) -> JSONResponse:
        parsed = await parse(request)
        if isinstance(parsed, JSONResponse):
            return parsed
        _, mcp_url = parsed
        t0 = time.perf_counter()
        try:

            async def work(client: Client) -> dict[str, Any]:
                tools = await client.list_tools()
                return {"tools": [_tool_dict(t) for t in tools.tools]}

            data = await _with_client(mcp_url, default_mcp_url, work)
            data["mcp_url"] = mcp_url
            data["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 1)
            return JSONResponse(data)
        except Exception as exc:  # noqa: BLE001
            return JSONResponse(
                {"error": str(exc), "mcp_url": mcp_url},
                status_code=502,
            )

    async def api_call(request: Request) -> JSONResponse:
        parsed = await parse(request)
        if isinstance(parsed, JSONResponse):
            return parsed
        body, mcp_url = parsed
        tool = body.get("tool")
        arguments = body.get("arguments") or {}
        if not tool:
            return JSONResponse({"error": "missing tool"}, status_code=400)
        t0 = time.perf_counter()
        try:

            async def work(client: Client) -> dict[str, Any]:
                result = await client.call_tool(str(tool), arguments)
                payload: dict[str, Any] = {
                    "tool": tool,
                    "arguments": arguments,
                    "is_error": bool(result.is_error),
                }
                if result.structured_content is not None:
                    payload["structured_content"] = result.structured_content
                else:
                    payload["content"] = _serialize(result.content)
                return payload

            data = await _with_client(mcp_url, default_mcp_url, work)
            data["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 1)
            data["mcp_url"] = mcp_url
            status = 200 if not data.get("is_error") else 502
            return JSONResponse(data, status_code=status)
        except Exception as exc:  # noqa: BLE001
            return JSONResponse(
                {
                    "error": str(exc),
                    "tool": tool,
                    "arguments": arguments,
                    "mcp_url": mcp_url,
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
                },
                status_code=502,
            )

    return Starlette(
        routes=[
            Route("/", home),
            Route("/api/tools", api_tools, methods=["POST"]),
            Route("/api/call", api_call, methods=["POST"]),
        ]
    )


def _serialize(content: Any) -> Any:
    try:
        return json.loads(json.dumps(content, default=lambda o: getattr(o, "__dict__", str(o))))
    except TypeError:
        return str(content)


def main() -> None:
    parser = argparse.ArgumentParser(description="MJCube MCP developer playground")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--mcp-url", default=DEFAULT_MCP)
    args = parser.parse_args()
    if args.host not in LOOPBACK_HOSTS:
        # The playground has no auth of its own and can use MJCUBE_HTTP_TOKEN.
        parser.error(f"--host {args.host} is not a loopback address; the playground is local-only")
    print(f"UI  http://{args.host}:{args.port}/")
    print(f"MCP {args.mcp_url}")
    uvicorn.run(
        build_app(args.mcp_url, args.port), host=args.host, port=args.port, log_level="info"
    )


if __name__ == "__main__":
    main()
