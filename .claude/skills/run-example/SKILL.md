---
name: run-example
description: Run one of this repo's numbered example scripts (00_…12_) the right way with uv. Use when asked to run, try, or test an example, e.g. "run 06", "run evaluation01", "try the mcp chat", "run ask_claude".
---

# Run an example script

All Python examples share the root uv project (`pyproject.toml`, `uv.lock`, `.venv`) and the root `.env`. `uv run` finds the root project from any sub-folder.

## Steps

1. **Check the environment is in place.** Run `uv sync` from the repo root if `.venv` is missing or `ModuleNotFoundError` appears. Never use `pip install`.
2. **Check that `.env` exists at the repo root.** Never print its contents, because it holds `ANTHROPIC_API_KEY`. To see whether a key is set, use a check that doesn't echo the value. For example:
   `uv run python -c "import os,dotenv;dotenv.load_dotenv();print(bool(os.getenv('ANTHROPIC_API_KEY')))"`
3. **`cd` into the example's folder, then run the file.** Some scripts read or write files relative to the CWD; for example, `04_evaluation` writes `dataset.json`.
   ```powershell
   cd 01_ask_claude; uv run ask_claude.py
   ```
   Quote file names that contain spaces, e.g. `uv run "sample_using _linear_mcp.py"`.
4. **Some folders need extra setup:**
   - `02_ask2_claude` needs the helpers on the path:
     `$env:PYTHONPATH="..\00_helpers"; uv run ask2_claude.py`. In bash: `PYTHONPATH=../00_helpers uv run ask2_claude.py`.
   - For `11_mcp_example/cli_project`, run `uv run main.py`. It requires `CLAUDE_MODEL` (e.g. `claude-sonnet-5-5`) in `.env`. Set `USE_UV=1` to start the MCP server through uv. `uv run mcp_client.py` is a silent connection test, so no output is expected.
   - `05_Clinic-Wait-Time` is Node.js, not uv: run `npm install`, then `npm start`.
   - `04_evaluation/evaluation02.py` is unfinished (`PromptEvaluator` is undefined). Say so rather than trying to fix it silently.
5. **Report what the script printed.** If it fails, see "Common failures" below.

## Guardrails

- Every run makes real, billed API calls. Run only what was asked.
- **Never** run `09_managed_agent/delete_managed_agent.py` without explicit confirmation in the current conversation. It deletes all sessions and environments and archives all agents in the account.
- Interactive scripts (e.g. `cli_project/main.py`) wait for input. Tell the user to run those in their own terminal.

## Common failures

- `TypeError: ... unexpected keyword argument 'temperature'` (or `top_p`/`top_k`): use the `modernize-api-call` skill.
- `APIConnectionError` or SSL errors: use the `diagnose-connection` skill.
- `ModuleNotFoundError`: the script wasn't run with `uv run`, or the dependency is missing. Add it with `uv add` (see the `add-example-or-dep` skill).
