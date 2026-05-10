import argparse
import time

from reachy_bot.config import load_yaml


def run_reachy(config_path: str, dry_run: bool = True) -> None:
    config = load_yaml(config_path)
    reachy = config.get("reachy", {})
    camera = reachy.get("camera", {})
    command_source = reachy.get("command_source", "keyboard")

    if dry_run:
        print("Reachy Mini dry run")
        print(f"  command_source: {command_source}")
        print(f"  camera: {camera if camera.get('enabled', False) else 'disabled'}")
        return

    from reachy_mini import ReachyMini

    with ReachyMini() as reachy_mini:
        print(f"Reachy Mini connected: {reachy_mini}")
        print(f"Command listener source: {command_source}")
        print("Press Ctrl+C to stop.")
        try:
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("Stopping Reachy Mini listener")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="reachy-bot-reachy")
    parser.add_argument("--config", default="configs/reachy.yaml")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    run_reachy(args.config, dry_run=not args.execute)


if __name__ == "__main__":
    main()
