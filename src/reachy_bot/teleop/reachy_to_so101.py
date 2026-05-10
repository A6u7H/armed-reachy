import argparse
import math
import time
from typing import Any

from reachy_bot.config import load_yaml
from reachy_bot.teleop.mapping import ReachyToSO101Mapper


def _degrees(rad: float) -> float:
    return math.degrees(float(rad))


def _pose_euler_degrees(head_pose: Any) -> tuple[float, float, float]:
    try:
        from scipy.spatial.transform import Rotation

        rotation = Rotation.from_matrix(head_pose[:3, :3])
        roll, pitch, yaw = rotation.as_euler("xyz", degrees=True)
        return float(roll), float(pitch), float(yaw)
    except Exception:
        matrix = head_pose
        roll = math.degrees(math.atan2(matrix[2][1], matrix[2][2]))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, -matrix[2][0]))))
        yaw = math.degrees(math.atan2(matrix[1][0], matrix[0][0]))
        return roll, pitch, yaw


def read_reachy_state(reachy: Any) -> dict[str, float]:
    head_pose = reachy.get_current_head_pose()
    head_joints, antennas = reachy.get_current_joint_positions()
    head_roll_deg, head_pitch_deg, head_yaw_deg = _pose_euler_degrees(head_pose)

    antenna_right_deg = _degrees(antennas[0]) if len(antennas) > 0 else 0.0
    antenna_left_deg = _degrees(antennas[1]) if len(antennas) > 1 else 0.0

    return {
        "head_roll_deg": head_roll_deg,
        "head_pitch_deg": head_pitch_deg,
        "head_yaw_deg": head_yaw_deg,
        "body_yaw_deg": _degrees(head_joints[0]) if head_joints else head_yaw_deg,
        "antenna_right_deg": antenna_right_deg,
        "antenna_left_deg": antenna_left_deg,
        "antenna_spread_deg": abs(antenna_right_deg - antenna_left_deg),
        "antenna_mean_deg": (antenna_right_deg + antenna_left_deg) / 2.0,
    }


def _reachy_kwargs(config: dict[str, Any]) -> dict[str, Any]:
    reachy = config.get("reachy", {})
    connection = reachy.get("connection", {})
    return {
        "robot_name": connection.get("robot_name", "reachy_mini"),
        "host": connection.get("host", "reachy-mini.local"),
        "port": int(connection.get("port", 8000)),
        "connection_mode": connection.get("connection_mode", "auto"),
        "spawn_daemon": bool(connection.get("spawn_daemon", False)),
        "use_sim": bool(connection.get("use_sim", False)),
        "timeout": float(connection.get("timeout", 5.0)),
        "automatic_body_yaw": bool(connection.get("automatic_body_yaw", True)),
        "media_backend": connection.get("media_backend", "no_media"),
    }


def _build_so101_robot(config: dict[str, Any]) -> Any:
    try:
        from lerobot.robots.so101_follower import SO101Follower, SO101FollowerConfig
    except ModuleNotFoundError as exc:
        if exc.name == "lerobot":
            raise RuntimeError("LeRobot is not installed. Run `uv sync` before using --execute.") from exc
        raise

    robot = config["robot"]
    kwargs = {
        "port": robot["port"],
        "id": robot.get("id"),
        "use_degrees": bool(robot.get("use_degrees", False)),
    }
    for key in ("max_relative_target", "disable_torque_on_disconnect"):
        if key in robot:
            kwargs[key] = robot[key]

    return SO101Follower(SO101FollowerConfig(**kwargs))


def _print_action(action: dict[str, float]) -> None:
    values = ", ".join(f"{joint}={value:.2f}" for joint, value in action.items())
    print(values)


def _dry_run(mapping_config: dict[str, Any], so101_config: dict[str, Any]) -> None:
    mapper = ReachyToSO101Mapper.from_config(mapping_config)
    robot = so101_config.get("robot", {})
    unit = "degrees" if robot.get("use_degrees", False) else "LeRobot normalized units"

    print("Reachy -> SO-101 bridge dry run")
    print(f"  SO-101 port: {robot.get('port')}")
    print(f"  SO-101 action units: {unit}")
    print("  Mapping:")
    for line in mapper.describe():
        print(f"    {line}")
    print("Run with --execute to connect Reachy Mini and move the SO-101 arm.")


def run_reachy_to_so101(
    reachy_config_path: str = "configs/reachy.yaml",
    so101_config_path: str = "configs/so101.yaml",
    mapping_config_path: str = "configs/reachy_to_so101.yaml",
    dry_run: bool = True,
    duration_s: float | None = None,
) -> None:
    reachy_config = load_yaml(reachy_config_path)
    so101_config = load_yaml(so101_config_path)
    mapping_config = load_yaml(mapping_config_path)

    if dry_run:
        _dry_run(mapping_config, so101_config)
        return

    from reachy_mini import ReachyMini

    control = mapping_config.get("control", {})
    fps = float(control.get("fps", 20))
    period_s = 1.0 / fps
    print_every_s = float(control.get("print_every_s", 0.5))
    calibrate_robot = bool(control.get("calibrate_robot", True))

    mapper = ReachyToSO101Mapper.from_config(mapping_config)
    robot = _build_so101_robot(so101_config)

    start = time.perf_counter()
    next_print = start
    next_tick = start

    with ReachyMini(**_reachy_kwargs(reachy_config)) as reachy:
        robot.connect(calibrate=calibrate_robot)
        try:
            print("Reachy -> SO-101 bridge running. Press Ctrl+C to stop.")
            while True:
                state = read_reachy_state(reachy)
                action = mapper.map_state(state)
                sent_action = robot.send_action(action)

                now = time.perf_counter()
                if now >= next_print:
                    _print_action(sent_action)
                    next_print = now + print_every_s

                if duration_s is not None and now - start >= duration_s:
                    break

                next_tick += period_s
                time.sleep(max(0.0, next_tick - time.perf_counter()))
        except KeyboardInterrupt:
            print("Stopping Reachy -> SO-101 bridge")
        finally:
            robot.disconnect()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="reachy-bot-reachy-arm")
    parser.add_argument("--reachy-config", default="configs/reachy.yaml")
    parser.add_argument("--so101-config", default="configs/so101.yaml")
    parser.add_argument("--mapping-config", default="configs/reachy_to_so101.yaml")
    parser.add_argument("--duration-s", type=float, default=None)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    run_reachy_to_so101(
        reachy_config_path=args.reachy_config,
        so101_config_path=args.so101_config,
        mapping_config_path=args.mapping_config,
        dry_run=not args.execute,
        duration_s=args.duration_s,
    )


if __name__ == "__main__":
    main()
