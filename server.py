"""Standard plain MCP server (official Python SDK quickstart).

Start:
  uv sync
  uv run server.py

Inspector:
  uv run mcp dev server.py
"""

from __future__ import annotations

from mcp.server import MCPServer

mcp = MCPServer("Demo")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Greet someone by name."""
    return f"Hello, {name}!"


@mcp.prompt()
def greet_user(name: str, style: str = "friendly") -> str:
    """Generate a greeting prompt."""
    styles = {
        "friendly": "Please write a warm, friendly greeting",
        "formal": "Please write a formal, professional greeting",
        "casual": "Please write a casual, relaxed greeting",
    }
    return f"{styles.get(style, styles['friendly'])} for someone named {name}."


def main() -> None:
    # STDIO: nichts nach stdout schreiben außer dem Protokoll.
    mcp.run()


if __name__ == "__main__":
    main()
