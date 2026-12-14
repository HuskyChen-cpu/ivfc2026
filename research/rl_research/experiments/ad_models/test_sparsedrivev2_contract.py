#!/usr/bin/env python3
"""CPU-only contract check of SparseDriveV2's Bench2Drive branch.

SparseDriveV2 (arXiv 2603.29163, ECCV 2026) reports B2D DS 89.15 / SR 70.00
with a ResNet-50. The Bench2Drive agent uses:
  * 6 RGB cameras at 1600x900, rendered at resize_scale=0.44 -> 704x396,
    FOV 70 (front/side) and 110 (back);
  * a 512x512 `bev` pseudo-camera, only when IS_BENCH2DRIVE is set;
  * LiDAR transform (not point cloud) for ego/global pose;
  * IMU/GNSS/SPEED and route target points;
  * `lat_reg_final` path (15x2, [lateral, forward]) + `lon_reg_final`
    speed sequence (6, m/s at 0.5 s).

The output can be resampled to AutoMoT's 6x2 @0.5s. The hardcoded B2D
`lidar2cam/lidar2img` and `bev` must be replaced with fixed-rig calibration.

License inconsistency: the bench2drive branch root LICENSE is MIT, while the
main branch is Apache-2.0. Resolve before submission use.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/sparsedrivev2")
AGENT = REPO / "team_code/sparsedrive_b2d_agent.py"
PID = REPO / "team_code/pid_controller.py"
CONFIG = REPO / "projects/configs/sparsedrive_stage2.py"
README = REPO / "README.md"
LICENSE = REPO / "LICENSE"
LICENSE_MAIN = REPO / "LICENSE_main_apache.txt"
QUICK = REPO / "docs/quick_start.md"
REQ = REPO / "requirement.txt"


def path_speed_to_6x2(lat_path: np.ndarray, speeds: np.ndarray) -> np.ndarray:
    """Resample SparseDriveV2 `lat_reg_final` [lateral, forward] to 6x2.

    `lat_reg_final` is [left, forward], not [forward, lateral]. Convert to
    AutoMoT [forward, lateral_right] = [forward, -left] first.

    This is a CPU-only shape/semantics check, not the official controller.
    """
    lat_path = np.asarray(lat_path, dtype=np.float64)
    speeds = np.asarray(speeds, dtype=np.float64).reshape(-1)
    assert lat_path.ndim == 2 and lat_path.shape[1] == 2
    assert speeds.shape == (6,)

    # [lateral_left, forward] -> [forward, lateral_right]
    path = np.stack([lat_path[:, 1], -lat_path[:, 0]], axis=1)

    # lat_reg_final starts at the first 1 m point; add the ego origin.
    path = np.vstack([np.zeros((1, 2), dtype=np.float64), path])
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.concatenate(([0.0], np.cumsum(seg)))
    targets = np.cumsum(speeds * 0.5)
    out = np.empty((6, 2), dtype=np.float64)
    for i, d in enumerate(targets):
        out[i, 0] = np.interp(d, s, path[:, 0])
        out[i, 1] = np.interp(d, s, path[:, 1])
    return out


def main() -> None:
    agent = AGENT.read_text()
    pid = PID.read_text()
    cfg = CONFIG.read_text()
    readme = README.read_text()
    quick = QUICK.read_text()
    req = REQ.read_text()

    assert "89.15" in readme and "70.00" in readme
    assert "ResNet-50" in cfg or "depth=50" in cfg
    assert "input_shape = (704, 384)" in cfg
    assert "fut_ts = 6" in cfg
    assert "lat_fut_ts = 15" in cfg
    assert "lon_fut_ts = 6" in cfg
    assert "time_points = [(0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3)]" in cfg

    assert "CAMERAS = ['CAM_FRONT', 'CAM_FRONT_RIGHT', 'CAM_FRONT_LEFT', 'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']" in agent
    assert "resize_scale = 0.44" in agent
    assert "W = 1600 * resize_scale" in agent
    assert "H = 900 * resize_scale" in agent
    assert "'id': 'CAM_FRONT'" in agent
    assert "'fov': 70" in agent and "'fov': 110" in agent
    assert "'id': 'bev'" in agent and "'width': 512, 'height': 512" in agent
    assert "if IS_BENCH2DRIVE:" in agent
    assert "'id': 'LIDAR_TOP'" in agent
    assert "input_data['LIDAR_TOP']" not in agent
    assert "sensor.lidar.ray_cast" in agent
    assert "self.lidar2cam = {" in agent and "self.lidar2img = {}" in agent
    assert "self.lidar2ego = np.array" in agent

    # Output contract.
    assert '"lat_reg_final"' in pid and '"lon_reg_final"' in pid
    assert "desired_speed = output[lon][0].numpy()" in pid
    assert "local_pos = output[lat].numpy()" in pid
    assert "output_data_batch[0]['img_bbox']" in agent

    # 15 x 1 m path [lateral, forward] + 6 x 0.5 s speeds -> 6 x 2 at 0.5 s.
    lat_path = np.stack([np.zeros(15), np.arange(1, 16, dtype=np.float64)], axis=1)
    speeds = np.full(6, 5.0)
    traj = path_speed_to_6x2(lat_path, speeds)
    assert traj.shape == (6, 2)
    assert np.allclose(traj[:, 1], 0.0)
    assert np.allclose(np.diff(traj[:, 0]), 2.5)  # 5 m/s * 0.5 s
    assert np.isclose(traj[-1, 0], 15.0)

    # The two branches disagree; do not assume the repo metadata is enough.
    assert LICENSE.read_text().lstrip().startswith("MIT License")
    assert "Apache License" in LICENSE_MAIN.read_text()

    # Environment is a separate Python 3.8 / torch 2.0.1 / mmcv 1.7.1 stack.
    assert "python=3.8" in quick
    assert "torch==2.0.1+cu118" in quick
    assert "mmcv_full==1.7.1" in req
    assert "deformable_aggregation" in quick

    print("OK: SparseDriveV2 Bench2Drive contract (CPU only).")
    print("  B2D 89.15/70.00; ResNet-50; 6 cameras 1600x900*0.44=704x396, FOV70/110")
    print("  extra bev 512x512 FOV50 (visualization only; model does not consume)")
    print("  output: lat_reg_final 15x2 + lon_reg_final 6 -> 6x2 @0.5s")
    print("  hardcoded lidar2cam/lidar2img need fixed-rig replacement")
    print("  license inconsistent: bench2drive MIT vs main Apache-2.0")
    print("  needs Python3.8 + torch2.0.1 + mmcv1.7.1 + CUDA deformable_aggregation")


if __name__ == "__main__":
    main()
