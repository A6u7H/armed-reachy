import json
from typing import Any

from reachy_bot.config import load_camera_profile


def cameras_from_profile(profile: str | None) -> dict[str, dict[str, Any]]:
    data = load_camera_profile(profile)
    cameras = data.get("cameras", {})
    if not isinstance(cameras, dict):
        raise ValueError("Camera profile must contain a 'cameras' mapping")
    return cameras


def as_lerobot_camera_arg(profile: str | None) -> str | None:
    cameras = cameras_from_profile(profile)
    if not cameras:
        return None
    return json.dumps(cameras, separators=(",", ":"))
