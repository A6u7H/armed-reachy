# Reachy Bot

Workspace for one system with two robots:

- Reachy Mini listens for high-level commands and can provide an additional camera view.
- LeRobot SO-101 handles arm teleoperation, data collection, fine-tuning, and policy runs.

The Reachy Mini app remains publishable under `projects/conversation`. Shared code for running the robots alone or together lives in `src/reachy_bot`.

## Layout

```text
configs/                 Robot and camera profiles
projects/conversation/   Reachy Mini app package
scripts/                 Direct local wrappers
src/reachy_bot/          Shared Python package
```

## Common Commands

Print the SO-101 teleoperation command:

```bash
uv run reachy-bot so101 teleoperate --camera-profile arm_camera
```

Find SO-101 motor ports or connected cameras:

```bash
uv run reachy-bot so101 find-ports
uv run reachy-bot so101 find-cameras
```

Record SO-101 data with both cameras:

```bash
uv run reachy-bot so101 record --camera-profile both_cameras --execute
```

Train a policy using the dataset settings in `configs/so101.yaml`:

```bash
uv run reachy-bot so101 train --execute
```

Run the combined coordinator:

```bash
uv run reachy-bot combined --camera-profile both_cameras --execute
```

Use Reachy Mini movement to directly control SO-101:

```bash
uv run reachy-bot reachy-arm
uv run reachy-bot reachy-arm --execute
```

Commands are dry-run by default and print the LeRobot command they would run. Add `--execute` when the hardware is connected and ready.
