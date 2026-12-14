#!/usr/bin/env python3
"""CPU-only SparseDriveV2 speed-unit check.

`get_vel_seq(..., mode="ego")` computes:

    dist = sum(||p_{i+1} - p_i||)
    vel  = dist / (end - start)

with 0.5 s intervals. So `lon_reg_final` is a speed in m/s, not a displacement
or a cumulative distance. To build 6x2, integrate `speed * 0.5 s`.

`control_pid()` also uses `lon_reg_final[0]` directly as `desired_speed` and
compares it with `speed` in m/s.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/sparsedrivev2")
DATASET = ROOT / "projects/mmdet3d_plugin/datasets/b2d_3d_dataset.py"
PID = ROOT / "team_code/pid_controller.py"
CFG = ROOT / "projects/configs/sparsedrive_stage2.py"


def main() -> None:
    dataset = DATASET.read_text()
    pid = PID.read_text()
    cfg = CFG.read_text()

    assert "vel = dist / (end - start)" in dataset
    assert "vel_seq.append(0)" in dataset and "vel_seq.append(vel)" in dataset
    assert "lon_fut_ts = 6" in cfg
    assert "time_points = [(0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3)]" in cfg
    assert 'lon = "lon_reg_final"' in pid
    assert "desired_speed = output[lon][0].numpy()" in pid
    assert "brake = desired_speed < self.brake_speed or (speed / desired_speed) > self.brake_ratio" in pid

    # Six 5 m/s intervals = 15 m, not 30 m (which would be displacement semantics).
    speeds = np.array([5.0, 5.0, 5.0, 5.0, 5.0, 5.0])
    distances = np.cumsum(speeds * 0.5)
    assert np.allclose(distances, [2.5, 5.0, 7.5, 10.0, 12.5, 15.0])
    assert not np.isclose(distances[-1], 30.0)

    print("OK: SparseDriveV2 speed semantics (CPU only).")
    print("  get_vel_seq: vel = distance / (end - start) -> m/s per 0.5 s interval")
    print("  lon_reg_final 6 values -> integrate *0.5 s to get distance")
    print("  PID uses lon_reg_final[0] directly as an m/s target")
    print("  confirmed: no displacement/cumulative-distance conversion")


if __name__ == "__main__":
    main()
