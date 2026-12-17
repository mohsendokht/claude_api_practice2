# claude_api_practice

Building with the Claude API: small, self-contained examples, one feature per folder.

> **Every script makes real API calls that are billed to your Anthropic account.**

## Prerequisites

- An Anthropic API key from https://console.anthropic.com
- [uv](https://docs.astral.sh/uv/) (see below). You don't need to install Python yourself, because uv downloads the right version.
- Node.js, only for `05_Clinic-Wait-Time`

## 1. Install uv

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

macOS / Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Other options: `winget install astral-sh.uv`, `brew install uv` or `pip install uv`.

Close and reopen the terminal, then check that it works:

```bash
uv --version
```

## 2. Set up the project (once, at the repo root)

```bash
git clone <repo-url>
cd claude_api_practice2
uv sync
```

`uv sync` reads `pyproject.toml`, `uv.lock` and `.python-version`. It creates a project-level virtual environment in `.venv/`, using Python 3.11 (downloaded if needed) and the exact locked package versions.

Next, create a file named `.env` in the repo root:

```
ANTHROPIC_API_KEY=your_api_key_here
```

Every script calls `load_dotenv()`, which searches upward from the current folder, so this single root `.env` works for every example folder. `.env` is git-ignored, so never commit your key.

You can also activate the venv. You don't need to if you use `uv run`, but it helps when an editor or plain `python` should use it:

```powershell
.venv\Scripts\activate          # Windows PowerShell
```
```bash
source .venv/bin/activate       # macOS / Linux
source .venv/Scripts/activate   # Git Bash on Windows
```

In VS Code, choose *Python: Select Interpreter* and pick `.venv`.

## 3. Run the examples

Each numbered folder is independent. Files in the same folder may belong together, for example a helper and the script that uses it. To run an example, **`cd` into its folder** and use `uv run`:

```bash
cd 01_ask_claude
uv run ask_claude.py
```

`uv run` finds the root `pyproject.toml` and uses the shared `.venv`, so you don't need to activate anything. Run scripts from inside their folder, because some read or write files next to themselves (for example, `04_evaluation` writes `dataset.json`).

| Folder | What it shows | How to run (from inside the folder) |
|---|---|---|
| `00_helpers` | Shared `chat` helpers (not run directly) | — |
| `01_ask_claude` | Basic Messages API call, system prompt | `uv run ask_claude.py` |
| `02_ask2_claude` | Uses the helpers in `00_helpers` | see the note below |
| `03_conversation_01` | Multi-turn conversation | `uv run conversation_01.py` |
| `04_evaluation` | Prompt evaluation | `uv run evaluation01.py` (`evaluation02.py` is unfinished) |
| `05_Clinic-Wait-Time` | Node.js app, not an API example | `npm install` then `npm start`, see its README |
| `06_server_tools` | Web search and code execution server tools | `uv run server_tools_web_search.py`, `uv run server_tools_code_execution.py` |
| `07_use_skills` | Agent Skills | `uv run sample_using_skill.py` |
| `08_use_mcp` | MCP connector | `uv run "sample_using _linear_mcp.py"` |
| `09_managed_agent` | Managed Agents | `uv run example_small_managed_agent.py` |
| `10_Claude_examples_pseudo_code` | One short example per feature | `uv run 001_classify.py`, etc. |
| `11_mcp_example/cli_project` | MCP client/server CLI chat app | `uv run main.py`, see the note below |

**File names with spaces** need quotes: `uv run "007_Structured output.py"`.

**`02_ask2_claude`** imports `claude_helper` from `00_helpers`, so add that folder to `PYTHONPATH`:

```powershell
$env:PYTHONPATH = "..\00_helpers"; uv run ask2_claude.py     # PowerShell
```
```bash
PYTHONPATH=../00_helpers uv run ask2_claude.py                # bash / macOS / Linux
```

**`09_managed_agent/delete_managed_agent.py`** deletes **all** sessions and environments and archives **all** agents in your account. Don't run it on an account that has resources you want to keep.

**`11_mcp_example/cli_project`** uses the shared root environment, which already includes `mcp` and `prompt-toolkit`. It also needs the Claude model ID in the root `.env`:

```
CLAUDE_MODEL=claude-sonnet-5-5
USE_UV=1        # optional: start mcp_server.py with "uv run" instead of "python"
```

Then run it from inside its folder. `main.py` starts `mcp_server.py` for you:

```bash
cd 11_mcp_example/cli_project
uv run main.py
```

`uv run mcp_client.py` is a quick connection test. It starts the server, connects and exits without printing anything.

## Adding a package

```bash
uv add <package>
```

This updates `pyproject.toml` and `uv.lock`. Commit both files so everyone gets the same versions.

## Claude Code plugin

`plugins/api-practice/` is a Claude Code plugin that packages this repo's tooling. It contains the skills and agent from `.claude/`, three slash commands (`/api-practice:run`, `/api-practice:modernize` and `/api-practice:diagnose`), the `11_mcp_example` document MCP server, and a hook that blocks `delete_managed_agent.py` and reads of `.env`. The repo root is also a local marketplace (`.claude-plugin/marketplace.json`). See [plugins/api-practice/README.md](plugins/api-practice/README.md).

To try it without installing:

```bash
claude --plugin-dir ./plugins/api-practice
```

To install it, run these from the repo root, inside Claude Code:

```
/plugin marketplace add ./
/plugin install api-practice@api-practice-local
```

To check it after making changes: `claude plugin validate ./plugins/api-practice` and `claude plugin validate .`

## Troubleshooting

**`anthropic.APIConnectionError: Connection error.` with `CERTIFICATE_VERIFY_FAILED: self signed certificate in certificate chain`**

This happens on corporate networks that inspect TLS traffic. First, make sure you're using the locked SDK version: run `uv sync` and start scripts with `uv run` (old `anthropic` versions installed with pip show this error). If it still happens:

- If uv itself fails to download, run `uv sync --native-tls` or set the environment variable `UV_NATIVE_TLS=1`.
- If a script fails, run `uv add truststore` and put these lines at the top of the script so Python trusts the operating system's certificate store:

  ```python
  import truststore
  truststore.inject_into_ssl()
  ```

**`ModuleNotFoundError`**: you're probably running a script with a Python that isn't the project's. Use `uv run <file>.py` instead of `python <file>.py`, or activate `.venv` first.
