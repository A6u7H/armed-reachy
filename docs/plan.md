# Plan

## Goal

Build one workspace that can run Reachy Mini and LeRobot SO-101 separately or together.

## Modes

- Reachy only: command listener, camera access, and future speech/vision logic.
- SO-101 only: calibration, teleoperation, dataset recording, and fine-tuning through LeRobot.
- Combined: Reachy Mini receives/sees high-level context and coordinates SO-101 actions.

## Camera Profiles

- `arm_camera`: use only the camera mounted for SO-101 manipulation data.
- `reachy_camera`: use only the Reachy Mini camera when exposed as an OpenCV/V4L2 camera.
- `both_cameras`: record both views into a LeRobot dataset.

If the Reachy Mini camera is not exposed as an OpenCV camera, add a LeRobot camera plugin later instead of coupling that logic to the SO-101 control code.
