#!/usr/bin/env python3
"""CPU-only check: SparseDriveV2 output is [lateral, forward], not [forward, lateral].

Evidence from the bench2drive branch:
  * stage2 config uses `path_mode="ego"`;
  * `get_future_waypoints(..., mode="ego")` builds `xy` as
    `next2cur_lidar[[1, 0], 3]` and then `xy[0] *= -1`;
  * with LiDAR x=forward, y=right, this is `[-right, forward] = [left, forward]`;
  * `control_pid()` uses `angle = 90 - atan2(aim[1], aim[0])`, which only
    makes sense if aim[0] is lateral and aim[1] is forward.

AutoMoT expects [forward, lateral] with +y = CARLA right, so the adapter must
do `[forward, lateral] = [sdv2[1], -sdv2[0]]` (assuming sdv2[0]=left).
The left/right sign still needs a single-frame CARLA smoke, but the axis order
is already clear.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/sparsedrivev2")
AGENT = ROOT / "team_code/sparsedrive_b2d_agent.py"
PID = ROOT / "team_code/pid_controller.py"
DATASET = ROOT / "projects/mmdet3d_plugin/datasets/b2d_3d_dataset.py"
CFG = ROOT / "projects/configs/sparsedrive_stage2.py"


def sdv2_lat_to_automot(lat: np.ndarray) -> np.ndarray:
    """[lateral_left, forward] -> [forward, lateral_right]."""
    lat = np.asarray(lat, dtype=np.float64)
    assert lat.ndim == 2 and lat.shape[1] == 2
    return np.stack([lat[:, 1], -lat[:, 0]], axis=1)


def main() -> None:
    agent = AGENT.read_text()
    pid = PID.read_text()
    dataset = DATASET.read_text()
    cfg = CFG.read_text()

    assert 'path_mode="ego"' in cfg
    assert "xy = next2cur_lidar[[1,0], 3]" in dataset
    assert "xy[...,0] *= -1" in dataset
    assert "angle = np.degrees(np.pi / 2 - np.arctan2(aim[1], aim[0])) / 90" in pid
    assert "local_pos = output[lat].numpy()" in pid

    # Straight path in SparseDriveV2 frame: lateral=0, forward=0/5/10.
    straight = np.array([[0.0, 0.0], [0.0, 5.0], [0.0, 10.0]])
    straight_auto = sdv2_lat_to_automot(straight)
    assert np.allclose(straight_auto, [[0, 0], [5, 0], [10, 0]])

    # Left path: lateral=+1, forward=0/5/10 -> AutoMoT lateral=-1 (right-negative).
    left = np.array([[1.0, 0.0], [1.0, 5.0], [1.0, 10.0]])
    left_auto = sdv2_lat_to_automot(left)
    assert np.allclose(left_auto, [[0, -1], [5, -1], [10, -1]])

    # Feeding the raw path would rotate it 90 degrees: first point (1,0)
    # is lateral, not forward.
    assert not np.allclose(left[1], left_auto[1])

    print("OK: SparseDriveV2 output frame (CPU only).")
    print("  target: get_future_waypoints(mode='ego') -> [-right, forward] = [left, forward]")
    print("  PID: angle = 90 - atan2(aim[1], aim[0]) -> aim[0] lateral, aim[1] forward")
    print("  adapter: [forward, lateral] = [sdv2[1], -sdv2[0]]")
    print("  raw 15x2 must NOT be used directly as AutoMoT [forward, lateral]")


if __name__ == "__main__":
    main()
