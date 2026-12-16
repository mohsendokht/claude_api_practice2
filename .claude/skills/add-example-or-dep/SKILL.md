---
name: add-example-or-dep
description: Add a new numbered example folder or a new Python dependency to this repo while keeping pyproject.toml, uv.lock, README.md and CLAUDE.md in step. Use when asked to add a package, create a new example/folder, or when a script fails with ModuleNotFoundError for a missing library.
---

# Add an example folder or dependency

## Adding a dependency

1. From anywhere in the repo, run `uv add <package>`, adding a version range if the example needs one. **Never** use `pip install`, which leaves `pyproject.toml` and `uv.lock` out of step.
2. Check that it imports: `uv run python -c "import <module>"`.
3. Update the dependency list in CLAUDE.md ("Current deps: …") and any matching mention in README.md.
4. Remind the user to commit `pyproject.toml` and `uv.lock` together.

## Adding a new example folder

1. Name the folder with the next free number, e.g. `13_<topic>`. Folders are independent, though files inside one folder may depend on each other.
2. Scripts should call `load_dotenv()` (it searches upward for the root `.env`), and should not get their own `pyproject.toml` or `.venv`.
3. Add a row to the run table in **README.md**: the folder, what it shows, and the exact `uv run …` command, quoting file names that contain spaces. Add any special setup, such as env vars or `PYTHONPATH`.
4. Add a short note to the "Structure notes" in **CLAUDE.md** if the folder has anything non-obvious: extra env vars, destructive scripts, unfinished files, or non-Python tooling.
5. Run the new script once with the `run-example` skill to confirm the README command works.
