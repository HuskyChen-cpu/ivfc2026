#!/usr/bin/env python3
"""CPU-only SparseDriveV2 LiDAR->ego check.

SparseDriveV2 hardcodes:
    lidar2ego = [[0, 1, 0, -0.39],
                 [-1, 0, 0, 0],
                 [0, 0, 1, 1.84],
                 [0, 0, 0, 1]]

That assumes a LiDAR yaw of about -90 deg at (-0.39, 0, 1.84).

The fixed-rig LIDAR_TOP is at (-0.4499, 0, 1.8068) with CARLA yaw about
-0.125 deg. Its `T_actor_from_sensor_carla` is the correct lidar->ego matrix.
The hardcoded matrix is therefore wrong by ~90 deg in yaw and ~6 cm in x.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
RIG = ROOT / "sdk/ivfc_mkz_scene0061_rig.json"
AGENT = ROOT / "rl_research/repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py"


def yaw_deg(matrix: np.ndarray) -> float:
    return math.degrees(math.atan2(float(matrix[1, 0]), float(matrix[0, 0])))


def main() -> None:
    rig = json.loads(RIG.read_text())
    agent = AGENT.read_text()
    lidar = rig["sensors"]["LIDAR_TOP"]
    fixed = np.asarray(lidar["T_actor_from_sensor_carla"], dtype=np.float64)

    assert "self.lidar2ego = np.array" in agent
    hard = np.array([[0.0, 1.0, 0.0, -0.39],
                     [-1.0, 0.0, 0.0, 0.0],
                     [0.0, 0.0, 1.0, 1.84],
                     [0.0, 0.0, 0.0, 1.0]])

    assert fixed.shape == (4, 4)
    assert np.allclose(fixed[3], [0, 0, 0, 1])
    assert np.allclose(fixed[:3, 3], [-0.4498847163, -3.256167e-07, 1.8067544496], atol=1e-6)
    assert abs(lidar["carla_rotation_deg"]["yaw"] - (-0.1246926775)) < 1e-6

    hard_yaw = yaw_deg(hard)
    fixed_yaw = yaw_deg(fixed)
    assert abs(hard_yaw - (-90.0)) < 1e-6
    assert abs(fixed_yaw) < 1.0
    assert abs(hard_yaw - fixed_yaw) > 80.0

    tx_diff = abs(float(hard[0, 3] - fixed[0, 3]))
    tz_diff = abs(float(hard[2, 3] - fixed[2, 3]))
    assert tx_diff > 0.05
    assert tz_diff > 0.03

    # The rig matrix is the replacement; it maps LiDAR origin to this ego point.
    assert np.allclose(fixed @ np.array([0, 0, 0, 1.0]), [fixed[0, 3], fixed[1, 3], fixed[2, 3], 1.0])

    print("OK: SparseDriveV2 lidar2ego gap (CPU only).")
    print(f"  hardcoded: t=[-0.39,0,1.84], yaw={hard_yaw:.2f} deg")
    print(f"  fixed:     t=[{fixed[0,3]:.4f},{fixed[1,3]:.4f},{fixed[2,3]:.4f}], yaw={fixed_yaw:.2f} deg")
    print(f"  diff: dx={tx_diff:.3f} m, dz={tz_diff:.3f} m, dyaw={abs(hard_yaw-fixed_yaw):.1f} deg")
    print("  => replace hardcoded lidar2ego with rig T_actor_from_sensor_carla")


if __name__ == "__main__":
    main()
