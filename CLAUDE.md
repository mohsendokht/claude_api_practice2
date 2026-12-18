# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A learning/practice repo for the Claude API ("Building with the Claude API"). Each numbered folder (`01_` … `12_`) is independent and explores one feature; files within a folder may be related. There is no build step, test suite, or linter — scripts are run directly and their output inspected.

## Setup and running

- Managed with **uv**: root `pyproject.toml` (non-package, `[tool.uv] package = false`), `uv.lock`, and `.python-version` (3.11). `uv sync` creates/updates the shared `.venv` at the repo root. Add dependencies with `uv add <pkg>` (never `pip install`), so `pyproject.toml` and `uv.lock` stay in sync. Current deps: `anthropic`, `python-dotenv`, `pydantic`, `mcp[cli]`, `prompt-toolkit`.
- API key comes from a single root `.env` (`ANTHROPIC_API_KEY=...`); every script calls `load_dotenv()`, which searches upward from the CWD.
- Run a script from its own folder with `uv run` (it finds the root project's `.venv`), since some write files relative to the CWD (e.g. `04_evaluation` writes `dataset.json`). Quote file names containing spaces:
  ```powershell
  cd 01_ask_claude; uv run ask_claude.py
  ```
- `02_ask2_claude` needs `00_helpers` on the path: `$env:PYTHONPATH="..\00_helpers"; uv run ask2_claude.py`.
- `11_mcp_example/cli_project` uses the root environment (it has no `pyproject.toml` of its own); run `uv run main.py` from inside it. `main.py` also needs `CLAUDE_MODEL` in `.env`; `USE_UV=1` makes it launch `mcp_server.py` via `uv run` instead of `python`. `app.egg-info/` there is a leftover from when it was a separate project.
- `README.md` holds the user-facing setup/run guide; keep it in step when changing setup or adding folders.
- Project skills in `.claude/skills/`: `run-example` (run a script correctly), `modernize-api-call` (fix `temperature`/prefill etc. for the 2.x SDK), `add-example-or-dep` (uv add + README/CLAUDE.md upkeep), `diagnose-connection` (APIConnectionError / TLS).
- Project subagents in `.claude/agents/`: `agent_py` (runs a script/snippet with uv and reports output), `agent_add_comment` (adds or updates a short header docstring/comment describing a file's purpose, key functions and warnings; only edits headers). `agent_add_comment` is not in the plugin.
- `plugins/api-practice/` is a Claude Code plugin with **copies** of those skills and of `agent_py`, plus commands, the document MCP server (copied from `11_mcp_example/cli_project/mcp_server.py`) and a `PreToolUse` guard hook. The root `.claude-plugin/marketplace.json` lists it as `api-practice@api-practice-local`. When you change `.claude/skills/*`, `.claude/agents/agent_py.md` or `mcp_server.py`, copy the change into the plugin and bump its `version`. Validate with `claude plugin validate ./plugins/api-practice`.
- Running any script makes real, billed API calls. `09_managed_agent/*` additionally creates (and then deletes/archives) Managed Agents resources; `delete_managed_agent.py` deletes **all** sessions/environments and archives **all** agents in the account.

## Structure notes

- `00_helpers/claude_helper.py` holds shared `chat` / `chat_sp` / `add_user_message` / `add_assistant_message` helpers. Only `02_ask2_claude` imports it (`from claude_helper import ...`), which works only when `00_helpers` is on `PYTHONPATH` — there is no package or `sys.path` setup. Most other scripts redefine their own helpers inline.
- Several scripts define a local `AnthropicModel(str, Enum)` of model IDs (e.g. `06_server_tools`, `01_ask_claude`) rather than sharing one.
- Older examples (`01`–`04`) target 4.x models and use patterns now rejected by current models (assistant prefill with stop sequences, `temperature`). Newer ones (`06`–`10`) use Claude 5.x models, server tools, Skills, the MCP connector (`client.beta.messages` + `mcp-client-2025-11-20`), Managed Agents (`client.beta.agents/environments/sessions`), and structured outputs (`messages.parse` with a Pydantic model).
- `04_evaluation/evaluation02.py` is incomplete: it references an undefined `PromptEvaluator` class.
- `05_Clinic-Wait-Time/` is a separate Node.js/Express app (not an API example) with JSON-file storage; see its own `README.md` (`npm install`, `npm start`, then `http://localhost:3000/patient` and `/staff`).
- `10_Claude_examples_pseudo_code/` holds short numbered per-feature examples (`001_classify.py` … `012_thinking_effort.py`); several file names contain spaces.
- `12_streaming_chat/` is currently empty.
- On the corporate network, TLS inspection causes `CERTIFICATE_VERIFY_FAILED` with old SDK versions (e.g. `anthropic` 0.51); the locked 2.x SDK works. Fallbacks: `UV_NATIVE_TLS=1` for uv, `truststore.inject_into_ssl()` for scripts.
