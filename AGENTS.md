# Repository Guidelines

## Project Structure & Module Organization

This repository is a Python workspace for coordinating Reachy Mini and a LeRobot SO-101 arm.

- `src/reachy_bot/` contains shared runtime code.
  - `reachy/` handles Reachy Mini listener and camera helpers.
  - `so101/` wraps LeRobot SO-101 setup, calibration, recording, and training commands.
  - `cameras/` converts camera profiles into LeRobot arguments.
  - `orchestrator.py` coordinates combined robot modes.
- `configs/` stores robot configuration. Camera profiles live in `configs/recording/`.
- `scripts/` contains direct local wrappers for common tasks.
- `projects/conversation/` is the standalone publishable Reachy Mini app.
- `data/` and `outputs/` are local generated artifacts and should not be committed.
- Put future tests in `tests/`, mirroring the `src/reachy_bot/` package structure.

## Build, Test, and Development Commands

- `uv sync` installs dependencies from `pyproject.toml` and `uv.lock`.
- `uv lock` updates the lockfile after dependency changes.
- `uv run reachy-bot so101 find-ports` prints/runs SO-101 port discovery.
- `uv run reachy-bot so101 teleoperate --camera-profile arm_camera` builds a LeRobot teleoperation command.
- `uv run reachy-bot so101 record --camera-profile both_cameras --execute` records with both configured cameras.
- `uv run reachy-bot combined --camera-profile both_cameras` dry-runs the combined Reachy/SO-101 mode.
- `uv run reachy-mini-app-assistant check projects/conversation` validates the Reachy Mini app layout.
- `.venv/bin/python -m compileall -q main.py src scripts` checks Python syntax quickly.

Commands are dry-run by default unless they include `--execute`.

## Coding Style & Naming Conventions

Use Python 3.12-compatible code in the root package. Keep modules small and hardware-specific behavior isolated by package. Use 4-space indentation, type hints for public helpers, `snake_case` for functions/files, and `PascalCase` for classes. Prefer YAML configs over hard-coded ports, camera indices, dataset IDs, or task text.

## Testing Guidelines

There is no full test suite yet. Add tests under `tests/` using `pytest`; name files `test_*.py`. Prefer dry-run tests that assert generated LeRobot command arguments rather than tests requiring connected hardware. Run `uv run pytest` once tests exist.

## Commit & Pull Request Guidelines

This repository has no established commit history yet. Use short imperative commit messages, for example `Add SO-101 camera profiles`. Pull requests should describe the robot mode affected, list config changes, include the commands used for validation, and note whether hardware was connected.

## Security & Configuration Tips

Do not commit Hugging Face tokens, local device secrets, datasets, or training outputs. Keep machine-specific ports and camera indices in `configs/*.yaml`.
