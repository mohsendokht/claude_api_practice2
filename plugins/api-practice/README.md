# api-practice plugin

Claude Code plugin for this repo. Everything is namespaced `api-practice:`.

| Part | What |
|---|---|
| Skills | `run-example`, `modernize-api-call`, `add-example-or-dep`, `diagnose-connection` (copies of `.claude/skills/`) |
| Agent | `agent_py`: runs a script or snippet with uv and reports the output |
| Commands | `/api-practice:run <example>`, `/api-practice:modernize <file>`, `/api-practice:diagnose [error]` |
| MCP server | `documents`: copy of `11_mcp_example/cli_project/mcp_server.py` (read/edit in-memory docs), launched with `uv run --no-project --with mcp[cli]` |
| Hook | `PreToolUse` guard (`hooks/guard.py`): blocks running `delete_managed_agent.py` and reading `.env` files |

Needs `uv` on PATH (for the MCP server and the hook).

The skills and agent are copies; if you change `.claude/skills/*` or `.claude/agents/agent_py.md`, copy the change here too and bump `version` in `.claude-plugin/plugin.json`.

## Install

From the repo root, in Claude Code:

```
/plugin marketplace add ./
/plugin install api-practice@api-practice-local
```

Or try it without installing: `claude --plugin-dir ./plugins/api-practice`.
