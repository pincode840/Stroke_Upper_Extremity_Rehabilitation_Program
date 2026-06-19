# Stroke Upper Extremity Rehabilitation Program

This repository contains a Pygame-based reaching-task program for upper-limb
rehabilitation practice and measurement. Although the file is currently named
`test.py`, it is an executable experiment program.

## What It Does

The program displays a center target and reaching targets on a full-HD screen.
The participant moves the mouse from the center to the target after a start
signal. The program records trial results such as target position, wait time,
success/failure and movement time.

## Experiment Modes

| Mode | Description |
| --- | --- |
| `1` | Fixed-distance targets in 8 directions |
| `2` | Random-distance targets in 8 directions |

## Logged Data

Results are saved under `results/` as CSV files. Logged columns include:

- `subject_id`
- `experiment_mode`
- `trial_num`
- `target_direction`
- `target_pos_x`, `target_pos_y`
- `target_radius`
- `go_timestamp`
- `wait_duration`
- `result`
- `movement_time`

## How To Run

```bash
pip install -r requirements.txt
python test.py
```

The program opens a `1920 x 1080` Pygame window. Run it on a display that can
show that resolution, or edit `SCREEN_WIDTH` and `SCREEN_HEIGHT` in `test.py`.

## Current Status

Prototype rehabilitation-task program. Recommended next cleanup:

1. Rename `test.py` to something clearer, such as `reaching_task.py`.
2. Add a configuration file for screen size, trial count and timing.
3. Add a short protocol section explaining participant posture and device setup.
