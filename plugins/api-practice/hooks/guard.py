"""PreToolUse guard for the api-practice plugin.

Reads the hook event JSON from stdin. Exits 2 (block, reason on stderr) for:
  - shell commands that run 09_managed_agent/delete_managed_agent.py
  - Read of a .env / .env.* file
Otherwise exits 0.
"""
import json
import re
import sys
from pathlib import PurePath


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # not our business; never break the session on bad input

    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}

    if tool in ("Bash", "PowerShell"):
        command = tool_input.get("command", "")
        if "delete_managed_agent" in command:
            print(
                "Blocked by api-practice plugin: delete_managed_agent.py deletes ALL "
                "sessions/environments and archives ALL agents in the account. "
                "Ask the user to run it themselves if they really mean it.",
                file=sys.stderr,
            )
            return 2

    if tool == "Read":
        name = PurePath(tool_input.get("file_path", "").replace("\\", "/")).name
        if re.fullmatch(r"\.env(\..+)?", name) and name != ".env.example":
            print(
                "Blocked by api-practice plugin: .env files hold API keys and must not be read.",
                file=sys.stderr,
            )
            return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
