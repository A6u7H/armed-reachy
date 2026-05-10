import argparse

from reachy_bot.so101.commands import run_operation


def record_main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="reachy-bot-record")
    parser.add_argument("--config", default="configs/so101.yaml")
    parser.add_argument("--camera-profile", default="arm_camera")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    run_operation("record", args.config, args.camera_profile, dry_run=not args.execute)


def train_main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="reachy-bot-train")
    parser.add_argument("--config", default="configs/so101.yaml")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    run_operation("train", args.config, camera_profile=None, dry_run=not args.execute)
