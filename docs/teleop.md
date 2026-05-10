# Teleoperation Guide

This project supports two manual control modes for the SO-101 follower arm. Use only one mode at a time.

## Teleoperate With Reachy

Use this mode when Reachy Mini head and antenna movement should directly command the SO-101 follower arm.

```text
Reachy head / antennas
        -> computer mapping loop
        -> SO-101 follower joint targets
```

Relevant files:

- `configs/reachy.yaml`: Reachy connection settings.
- `configs/so101.yaml`: SO-101 follower port, ID, and safety settings.
- `configs/reachy_to_so101.yaml`: mapping from Reachy signals to SO-101 joints.

Current default mapping:

```text
head yaw        -> shoulder_pan.pos
head pitch      -> shoulder_lift.pos
head roll       -> elbow_flex.pos
right antenna   -> wrist_flex.pos
left antenna    -> wrist_roll.pos
antenna spread  -> gripper.pos
```

Dry-run the mapping:

```bash
uv run reachy-bot reachy-arm
```

Run live for a short test:

```bash
uv run reachy-bot reachy-arm --duration-s 10 --execute
```

Start with small output ranges in `configs/reachy_to_so101.yaml`. If a joint moves in the wrong direction, swap that joint's `output_min` and `output_max`.

## Operate With Leading Arm

Use this mode when an SO-101 leader arm should mirror motion onto the SO-101 follower arm through LeRobot.

```text
SO-101 leader arm
        -> LeRobot teleoperator
        -> SO-101 follower arm
```

Relevant file:

- `configs/so101.yaml`: both `robot:` follower settings and `teleop:` leader settings.

Find connected ports:

```bash
uv run reachy-bot so101 find-ports
```

After setting the correct ports in `configs/so101.yaml`, set up and calibrate both arms:

```bash
uv run reachy-bot so101 setup-follower --execute
uv run reachy-bot so101 setup-leader --execute
uv run reachy-bot so101 calibrate-follower --execute
uv run reachy-bot so101 calibrate-leader --execute
```

Teleoperate without recording:

```bash
uv run reachy-bot so101 teleoperate --camera-profile arm_camera --execute
```

Teleoperate and record a dataset:

```bash
uv run reachy-bot so101 record --camera-profile both_cameras --execute
```

## Safety Notes

- Keep `robot.max_relative_target` small in `configs/so101.yaml` while testing.
- Test with `--duration-s 10` before running a longer Reachy-controlled session.
- Keep one hand near power or torque disable during first hardware tests.
- Do not run Reachy teleop and leader-arm teleop at the same time.
