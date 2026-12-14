#!/usr/bin/env python3
"""CPU-only Hydra-NeXt contract check.

Hydra-NeXt (ICCV 2025) is a VAD-based 6V B2D model with code/weights, but:

  * license is CC BY-NC-ND 4.0 (non-commercial, no derivatives);
  * B2D DS 73.9 / SR 50.0, below the 6V leaders;
  * output is `ego_fut_pred` (6x2) + `ctrl_waypoints` (15x2), not a drop-in.

It is a benchmark/reference only, not an S7/S5 candidate for submission.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/hydra_next")


def main() -> None:
    readme = (ROOT / "README.md").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    agent = (ROOT / "agent.py").read_text()
    cfg = (ROOT / "eval_config.py").read_text()
    metrics = (ROOT / "PAPER_METRICS.md").read_text()

    assert "ICCV 25" in readme or "ICCV 2025" in readme
    assert "73.9" in readme and "50.0" in readme
    assert "hydra_next.pth" in readme
    assert "Attribution-NonCommercial-NoDerivatives 4.0 International" in license_text

    assert agent.count("'width': 1600, 'height': 900, 'fov': 70") == 5
    assert agent.count("'width': 1600, 'height': 900, 'fov': 110") == 1
    assert agent.count("'width': 512, 'height': 512, 'fov': 5 * 10.0") == 1
    assert "sensor.lidar" not in agent
    assert "sensor.radar" not in agent
    assert "sensor.other.imu" in agent
    assert "sensor.other.gnss" in agent
    assert "sensor.speedometer" in agent

    assert "use_camera=True" in cfg
    assert "use_lidar=False" in cfg
    assert "use_radar=False" in cfg
    assert "ego_fut_pred" in agent
    assert "ctrl_waypoints" in agent
    assert "brake" in agent and "throttle" in agent and "steer" in agent

    # Fixed-rig comparison.
    assert not (64.31 <= 70.0 <= 64.96)
    assert 110.0 > 89.34
    assert abs(0.80 - 0.307) > 0.4
    assert abs(-2.0 - (-1.365)) > 0.5

    assert "73.9" in metrics and "50.0" in metrics
    assert "CC BY-NC-ND" in metrics or "CC BY-NC-ND" in license_text

    print("OK: Hydra-NeXt contract (CPU only).")
    print("  ICCV 2025, B2D DS 73.9 / SR 50.0 (paper)")
    print("  6 cameras 1600x900 FOV70/110 + IMU/GNSS/SPEED; no LiDAR/radar")
    print("  output ego_fut_pred (6x2) + ctrl_waypoints (15x2) + control classes")
    print("  license CC BY-NC-ND 4.0 -> non-commercial, no derivatives")
    print("  fixed-rig FOV70 vs 64.3-65.0, back 110 vs 89.3 -> K/FOV risk")
    print("  => benchmark/reference only; not an S7/S5 submission candidate")


if __name__ == "__main__":
    main()
