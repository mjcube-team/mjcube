# MJCube

```bash
uv sync
uv run server.py
```

Inspector: `uv run mcp dev server.py`

Der Server ist der **standard plain MCP** aus dem offiziellen Python-SDK-Quickstart. Der Code liegt in [`server.py`](server.py).

| Art | Name | Beschreibung |
| --- | --- | --- |
| Tool | `add` | Zwei Ganzzahlen addieren |
| Resource | `greeting://{name}` | Begrüßung für einen Namen |
| Prompt | `greet_user` | Vorlage (`friendly` / `formal` / `casual`) |

Voraussetzung: Python 3.12+ und [uv](https://docs.astral.sh/uv/). Lokale Pfade und Schlüssel nur in `.env` (Vorlage: [`.env.example`](.env.example)).

---

Team, Übungen, Tagesplan und Git-Ablauf liegen unter [`projekt/`](projekt/). Einstieg: [projekt/CONTRIBUTING.md](projekt/CONTRIBUTING.md), Plan: [projekt/docs/stufe-1.md](projekt/docs/stufe-1.md), Jira: [KAN-Board](https://maxileukam.atlassian.net/jira/software/projects/KAN/boards/1).
