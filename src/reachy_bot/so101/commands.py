import argparse
import shlex
import subprocess
from pathlib import Path
from typing import Any

from reachy_bot.cameras.registry import as_lerobot_camera_arg
from reachy_bot.config import load_yaml


def _bool(value: bool) -> str:
    return "true" if value else "false"


def _format_value(value: Any) -> str:
    if isinstance(value, bool):
        return _bool(value)
    return str(value)


def _setting(prefix: str, data: dict[str, Any], key: str) -> str:
    return f"--{prefix}.{key}={_format_value(data[key])}"


def _robot_args(config: dict[str, Any]) -> list[str]:
    robot = config["robot"]
    args = [
        _setting("robot", robot, "type"),
        _setting("robot", robot, "port"),
        _setting("robot", robot, "id"),
    ]
    for key in ("use_degrees", "max_relative_target", "disable_torque_on_disconnect"):
        if key in robot and robot[key] is not None:
            args.append(_setting("robot", robot, key))
    return args


def _teleop_args(config: dict[str, Any]) -> list[str]:
    teleop = config["teleop"]
    return [
        _setting("teleop", teleop, "type"),
        _setting("teleop", teleop, "port"),
        _setting("teleop", teleop, "id"),
    ]


def _camera_args(camera_profile: str | None) -> list[str]:
    cameras = as_lerobot_camera_arg(camera_profile)
    if cameras is None:
        return []
    return [f"--robot.cameras={cameras}"]


def build_command(operation: str, config_path: str, camera_profile: str | None = None) -> list[str]:
    config = load_yaml(config_path)

    if operation == "find-ports":
        return ["lerobot-find-port"]

    if operation == "find-cameras":
        return ["lerobot-find-cameras"]

    if operation == "setup-follower":
        return ["lerobot-setup-motors", *_robot_args(config)]

    if operation == "setup-leader":
        return ["lerobot-setup-motors", *_teleop_args(config)]

    if operation == "calibrate-follower":
        return ["lerobot-calibrate", *_robot_args(config)]

    if operation == "calibrate-leader":
        return ["lerobot-calibrate", *_teleop_args(config)]

    if operation == "teleoperate":
        return [
            "lerobot-teleoperate",
            *_robot_args(config),
            *_teleop_args(config),
            *_camera_args(camera_profile),
            "--display_data=true",
        ]

    if operation == "record":
        dataset = config["dataset"]
        return [
            "lerobot-record",
            *_robot_args(config),
            *_teleop_args(config),
            *_camera_args(camera_profile),
            _setting("dataset", dataset, "repo_id"),
            f"--dataset.single_task={dataset['single_task']}",
            f"--dataset.num_episodes={dataset['num_episodes']}",
            f"--dataset.push_to_hub={_bool(bool(dataset.get('push_to_hub', False)))}",
            "--display_data=true",
        ]

    if operation == "train":
        dataset = config["dataset"]
        policy = config["policy"]
        return [
            "lerobot-train",
            _setting("dataset", dataset, "repo_id"),
            _setting("policy", policy, "type"),
            f"--output_dir={policy['output_dir']}",
            f"--job_name={policy['job_name']}",
            f"--policy.device={policy['device']}",
            f"--wandb.enable={_bool(bool(policy.get('wandb_enable', False)))}",
        ]

    raise ValueError(f"Unsupported SO-101 operation: {operation}")


def format_command(command: list[str]) -> str:
    return " ".join(shlex.quote(part) for part in command)


def run_command(command: list[str], dry_run: bool) -> None:
    print(format_command(command))
    if dry_run:
        return
    subprocess.run(command, check=True)


def run_operation(
    operation: str,
    config_path: str = "configs/so101.yaml",
    camera_profile: str | None = None,
    dry_run: bool = True,
) -> None:
    command = build_command(operation, config_path=config_path, camera_profile=camera_profile)
    run_command(command, dry_run=dry_run)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="reachy-bot-so101")
    parser.add_argument(
        "operation",
        choices=[
            "find-ports",
            "find-cameras",
            "setup-follower",
            "setup-leader",
            "calibrate-follower",
            "calibrate-leader",
            "teleoperate",
            "record",
            "train",
        ],
    )
    parser.add_argument("--config", default="configs/so101.yaml")
    parser.add_argument("--camera-profile", default=None)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    run_operation(args.operation, args.config, args.camera_profile, dry_run=not args.execute)


def command_to_file(command: list[str], path: str | Path) -> None:
    Path(path).write_text(format_command(command) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
