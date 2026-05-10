import argparse

from reachy_bot.orchestrator import run_combined
from reachy_bot.reachy.listener import run_reachy
from reachy_bot.so101.commands import run_operation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="reachy-bot")
    subparsers = parser.add_subparsers(dest="command", required=True)

    reachy = subparsers.add_parser("reachy", help="Run only the Reachy Mini side")
    reachy.add_argument("--config", default="configs/reachy.yaml")
    reachy.add_argument("--execute", action="store_true")

    so101 = subparsers.add_parser("so101", help="Run SO-101 LeRobot operations")
    so101.add_argument(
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
    so101.add_argument("--config", default="configs/so101.yaml")
    so101.add_argument("--camera-profile", default=None)
    so101.add_argument("--execute", action="store_true")

    combined = subparsers.add_parser("combined", help="Run the combined Reachy/SO-101 coordinator")
    combined.add_argument("--reachy-config", default="configs/reachy.yaml")
    combined.add_argument("--so101-config", default="configs/so101.yaml")
    combined.add_argument("--camera-profile", default="both_cameras")
    combined.add_argument("--execute", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    if args.command == "reachy":
        run_reachy(args.config, dry_run=not args.execute)
        return

    if args.command == "so101":
        run_operation(
            args.operation,
            config_path=args.config,
            camera_profile=args.camera_profile,
            dry_run=not args.execute,
        )
        return

    if args.command == "combined":
        run_combined(
            reachy_config_path=args.reachy_config,
            so101_config_path=args.so101_config,
            camera_profile=args.camera_profile,
            dry_run=not args.execute,
        )
        return

    raise SystemExit(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
