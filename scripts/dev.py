"""Cross-platform developer tasks for MJCube (stdlib only, works on Windows, macOS, Linux).

Run from the repo root with any Python >= 3.11; commands use the project venv in `.venv/`.

  python scripts/dev.py setup        # create .venv, install, ingest sample, run smoke test
  python scripts/dev.py ingest       # rebuild the index from data/musterfirma
  python scripts/dev.py ingest --root data/authentic
  python scripts/dev.py smoke        # ingest sample + stdio/HTTP smoke test (what CI runs)
  python scripts/dev.py stdio        # MCP server over stdio
  python scripts/dev.py http         # MCP server over HTTP on 127.0.0.1:8000 (extra args pass through)
  python scripts/dev.py playground   # web UI on http://127.0.0.1:8765 (needs `http` running)

On Windows use `py -3 scripts\\dev.py ...` until the venv exists.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
BIN = VENV / ("Scripts" if sys.platform == "win32" else "bin")
EXE = ".exe" if sys.platform == "win32" else ""
PYTHON = BIN / f"python{EXE}"


def _tool(name: str) -> str:
    path = BIN / f"{name}{EXE}"
    if not path.exists():
        sys.exit(f"dev: {path} not found. Run `python scripts/dev.py setup` first.")
    return str(path)


def _run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode:
        sys.exit(result.returncode)


def setup(_: list[str]) -> None:
    if sys.version_info < (3, 11):
        sys.exit(f"dev: Python 3.11+ required, this is {sys.version.split()[0]}")
    if not PYTHON.exists():
        print(f"+ create venv {VENV}", flush=True)
        try:
            venv.create(VENV, with_pip=True)
        # Debian's patched venv calls sys.exit() when ensurepip is missing.
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            shutil.rmtree(VENV, ignore_errors=True)
            sys.exit(
                f"dev: could not create venv ({exc}). "
                "On Debian/Ubuntu install python3-venv (e.g. `sudo apt install python3.12-venv`)."
            )
    _run([str(PYTHON), "-m", "pip", "install", "-q", "--upgrade", "pip"])
    _run([str(PYTHON), "-m", "pip", "install", "-q", "-e", "."])
    smoke([])
    print("\nSetup complete. Next: see README 'Connecting Cursor'.")


def ingest(extra: list[str]) -> None:
    _run([_tool("mjcube-ingest"), "--reset", *extra])


def smoke(_: list[str]) -> None:
    ingest([])
    _run([str(PYTHON), "scripts/smoke_mcp.py"])


def stdio(extra: list[str]) -> None:
    _run([_tool("mjcube-mcp"), *extra])


def http(extra: list[str]) -> None:
    _run([_tool("mjcube-mcp-http"), *extra])


def playground(extra: list[str]) -> None:
    _run([str(PYTHON), "scripts/mcp_test_ui.py", *extra])


COMMANDS = {
    "setup": setup,
    "ingest": ingest,
    "smoke": smoke,
    "stdio": stdio,
    "http": http,
    "playground": playground,
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="MJCube developer tasks", epilog="Extra arguments are passed to the underlying command."
    )
    parser.add_argument("command", choices=COMMANDS)
    args, extra = parser.parse_known_args()
    try:
        COMMANDS[args.command](extra)
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
