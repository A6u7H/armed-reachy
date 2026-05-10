from pathlib import Path
from typing import Any

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "configs"
RECORDING_CONFIG_DIR = CONFIG_DIR / "recording"


def resolve_path(path: str | Path) -> Path:
    candidate = Path(path).expanduser()
    if candidate.is_absolute():
        return candidate
    return PROJECT_ROOT / candidate


def load_yaml(path: str | Path) -> dict[str, Any]:
    resolved = resolve_path(path)
    with resolved.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected mapping in {resolved}")
    return data


def load_robot_config(name: str) -> dict[str, Any]:
    return load_yaml(CONFIG_DIR / f"{name}.yaml")


def load_camera_profile(name: str | Path | None) -> dict[str, Any]:
    if name is None:
        return {"cameras": {}}

    path = Path(name)
    if path.suffix:
        return load_yaml(path)
    return load_yaml(RECORDING_CONFIG_DIR / f"{name}.yaml")
