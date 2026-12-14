#!/usr/bin/env python3
"""CPU-only static check of the SafeDriveVLA agent contract.

Source snapshot: `rl_research/repos/ad_models/safedrive_vla/` (CoRL 2026,
Apache-2.0). Key facts:
  * one front camera 1024x512 FOV110 at [-1.5, 0, 2.0], same as SimLingo;
  * IMU/GNSS/SPEED, no LiDAR/radar;
  * InternVL3-1B VLM + V-JEPA2 world model + path head (20 points);
  * action-token trajectory: horizon=10 at 4 Hz (2.5 s), not AutoMoT 6x2@0.5s;
  * target points / command prompt, same style as SimLingo.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/safedrive_vla")
CONFIG = REPO / "team_code/config.py"
EXP = REPO / "safedrive_vla/configs/experiment/safedrive_vla.yaml"
AGENT = REPO / "team_code/agent_safedrive.py"
LICENSE = REPO / "LICENSE"


def main() -> None:
    cfg = CONFIG.read_text()
    exp = EXP.read_text()
    agent = AGENT.read_text()

    assert "self.camera_width = 1024" in cfg
    assert "self.camera_height = 512" in cfg
    assert "self.camera_fov = 110" in cfg
    assert "self.camera_pos = [-1.5, 0.0, 2.0]" in cfg

    assert "variant: OpenGVLab/InternVL3-1B" in exp
    assert "num_points: 20" in exp
    assert "horizon: 10" in exp
    assert "hz: 4.0" in exp
    assert "world_model:" in exp

    # sensors: one rgb_0 camera + imu/gnss/speed, no LiDAR/radar.
    assert '"id": "rgb_0"' in agent
    assert "sensor.other.imu" in agent
    assert "sensor.other.gnss" in agent
    assert "sensor.speedometer" in agent
    assert "sensor.lidar" not in agent
    assert "sensor.other.radar" not in agent

    # target points / command prompt, output path + 10-step action trajectory.
    assert "target_points = np.array([ego_target_point, ego_next_target_point]" in agent
    assert "self.nav_signal = os.environ.get(\"SAFEDRIVE_NAV_SIGNAL\", \"target_point\")" in agent
    assert "def _predict_path" in agent
    assert "rollout_xy" in agent
    assert "half, full = 1, 3" in agent
    assert "trajectory[half] - trajectory[full]" in agent

    # 10 points at 4 Hz = 2.5 s; AutoMoT needs 6 points at 0.5 s = 3.0 s.
    n, hz = 10, 4.0
    span = (n - 1) / hz
    assert abs(span - 2.25) < 1e-9, span
    assert span < 3.0

    assert LICENSE.exists()
    assert "Apache License" in LICENSE.read_text()
    assert "CC BY-NC-ND" in (REPO / "README.md").read_text()

    print("OK: SafeDriveVLA contract (CPU only).")
    print("  camera: 1x 1024x512 FOV110 at [-1.5,0,2.0] (SimLingo-like)")
    print("  VLM: InternVL3-1B; path head: 20 points; action tokens: 10 @ 4Hz")
    print(f"  action-token span: {span:.2f}s (AutoMoT 6x2@0.5s needs 3.0s)")
    print("  nav: target points (default) or command; no LiDAR/radar")
    print("  license: Apache-2.0; B2D data CC BY-NC-ND")


if __name__ == "__main__":
    main()
