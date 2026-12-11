# Contributing to MJCube

Thanks for helping build MJCube! This guide covers how we work together: setup, branches and pull requests, checks, and code style. If something here is unclear or outdated, fixing it is a great first PR.

## 1. Get set up

Follow the [README](README.md) until the smoke test passes. The short version:

```powershell
py -3 scripts\dev.py setup          # Windows
```

```bash
python3 scripts/dev.py setup        # macOS / Linux
```

Background reading before your first code change:

- [`docs/architecture.md`](docs/architecture.md) – pipeline stages, security principles, roadmap
- [`docs/mcp-server.md`](docs/mcp-server.md) – MCP tools, transports, configuration
- [`docs/authentic-dataset.md`](docs/authentic-dataset.md) – the larger real-world test corpus

## 2. Branches and pull requests

`main` is protected: every change goes through a pull request. Do not push to `main` directly.

1. Update your local `main` and branch off it:

   ```bash
   git switch main
   git pull origin main
   git switch -c <type>/<short-description>
   ```

   Use a short, lowercase, kebab-case name with a type prefix, e.g. `feat/graph-connector`, `fix/ingest-encoding`, `docs/onboarding`. If you track work in Jira, put the key in the name (`feat/KAN-60-http-transport`). Branches created by Cursor agents use `cursor/...`.

2. Make focused commits with clear, imperative English messages ("Add Graph connector", not "changes").
3. Run the checks (section 3) locally.
4. Push and open a PR against `main`: `git push -u origin <branch>`. Fill in the PR template: what changed, why, and how you tested it.
5. Get a review. Keep PRs small enough to review in one sitting; split large work into several PRs.
6. After approval and green CI, the author merges (merge, squash, or rebase are all allowed). Delete the branch afterwards.

### Review rules for `main`

These rules are configured in the repository ruleset `main-schutz` (Settings → Rules) and apply to everyone:

- A pull request is required for every change to `main`; force-pushes and branch deletion are blocked.
- At least **one approving review** from another team member is required. GitHub does not let authors approve their own PRs, so ask a teammate.
- New pushes after an approval dismiss it, so the reviewer sees the final state. Re-request review after addressing feedback.
- CI (`smoke` job) must be green before merging. It is not a required status check in the ruleset yet, so this is on the author and reviewer.

When reviewing, check that the change does what the PR says, that the README/docs still match, and that the smoke test covers or still passes for the change. Prefer concrete suggestions over vague comments, and be kind.

## 3. Checks to run before opening a PR

CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs on Ubuntu and Windows. It installs the package, ingests the Musterfirma sample, runs a direct search assertion, and runs the MCP smoke test over stdio and HTTP. Run the same locally:

```powershell
py -3 scripts\dev.py smoke          # Windows
```

```bash
python3 scripts/dev.py smoke        # macOS / Linux
```

This re-indexes `data/musterfirma` (with `--reset`) and runs [`scripts/smoke_mcp.py`](scripts/smoke_mcp.py). It must end with `all smoke tests passed`.

If you change tools, transports, or auth, also try the change by hand: in the [playground](README.md#mcp-tool-playground-local-web-ui) (`dev.py http` in one terminal, `dev.py playground` in another) or in Cursor. If you add an MCP tool, extend `EXPECTED_TOOLS` and `exercise()` in `scripts/smoke_mcp.py`.

There is no unit-test suite or linter configured yet; adding one (e.g. pytest + ruff) is welcome as its own PR.

## 4. Code style

- **English for all code and API surface**: module, function, variable, and MCP tool/argument names, docstrings, log messages, and CLI help (`search`, `list_sources`, `principal`, not German names). Sample data and principals may stay German (`data/musterfirma/`, `vertrieb`, `technik`).
- **Docs in English** too, with a welcoming, clear tone. Give commands for Windows (PowerShell) and macOS/Linux when they differ.
- Python 3.11+, `from __future__ import annotations`, type hints on public functions, PEP 8 formatting (4-space indent, ~100-character lines), `pathlib.Path` for paths.
- Keep dependencies minimal; discuss new runtime dependencies in the PR description.
- Read and write files with `encoding="utf-8"`. Keep console output ASCII-safe, because the Windows console may not be UTF-8 (see PR #10).
- In stdio mode, stdout carries the MCP protocol: print diagnostics to **stderr** only.
- New settings get a CLI flag and/or an `MJCUBE_*` environment variable, documented in [`docs/mcp-server.md`](docs/mcp-server.md#configuration) and the README.
- MCP tools stay **read-only** in stage 1, must apply the ACL filter server-side, and must write to the audit log. Treat document content as untrusted input (prompt injection).

## 5. Data and secrets

- Never commit secrets, tokens, `.env` files, or real customer/employee data. `data/index/`, `data/logs/`, `.env`, and `.cursor/` are git-ignored.
- `data/musterfirma/` is synthetic. Third-party material (like `data/authentic/`) needs a clear license and attribution in [`docs/authentic-dataset.md`](docs/authentic-dataset.md).

## 6. Questions

Ask in the team channel or open a draft PR early and ask in the description. Happy hacking!
