import argparse

from reachy_bot.config import load_yaml
from reachy_bot.so101.commands import build_command, format_command


def run_combined(
    reachy_config_path: str = "configs/reachy.yaml",
    so101_config_path: str = "configs/so101.yaml",
    camera_profile: str = "both_cameras",
    dry_run: bool = True,
) -> None:
    reachy_config = load_yaml(reachy_config_path)
    reachy = reachy_config.get("reachy", {})
    so101_record_command = build_command("record", so101_config_path, camera_profile=camera_profile)

    print("Combined Reachy Mini + SO-101 mode")
    print(f"  Reachy command source: {reachy.get('command_source', 'keyboard')}")
    print(f"  Camera profile: {camera_profile}")
    print(f"  SO-101 record command: {format_command(so101_record_command)}")

    if dry_run:
        return

    print(
        "Combined execution is intentionally staged: start Reachy command handling, then run "
        "`reachy-bot so101 record --camera-profile both_cameras --execute` when ready."
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="reachy-bot-combined")
    parser.add_argument("--reachy-config", default="configs/reachy.yaml")
    parser.add_argument("--so101-config", default="configs/so101.yaml")
    parser.add_argument("--camera-profile", default="both_cameras")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    run_combined(args.reachy_config, args.so101_config, args.camera_profile, dry_run=not args.execute)


if __name__ == "__main__":
    main()
