from typing import Any


def reachy_camera_as_lerobot_config(reachy_config: dict[str, Any]) -> dict[str, Any] | None:
    camera = reachy_config.get("reachy", {}).get("camera", {})
    if not camera or not camera.get("enabled", False):
        return None

    if camera.get("mode") != "opencv":
        raise NotImplementedError(
            "Only OpenCV/V4L2 Reachy camera profiles can be passed directly to LeRobot. "
            "Use a LeRobot camera plugin for WebRTC/media-stream Reachy cameras."
        )

    name = camera.get("name", "reachy")
    return {
        name: {
            "type": "opencv",
            "index_or_path": camera.get("index_or_path", 0),
            "width": camera.get("width", 640),
            "height": camera.get("height", 480),
            "fps": camera.get("fps", 30),
        }
    }
