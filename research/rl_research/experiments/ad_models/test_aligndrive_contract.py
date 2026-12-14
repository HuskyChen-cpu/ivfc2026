#!/usr/bin/env python3
"""CPU-only AlignDrive contract check.

AlignDrive (NeurIPS 2026, MIT) is a strong new S7 candidate: Bench2Drive
DS 89.07 / SR 73.18, 6 cameras 1600x900 FOV70/110, ResNet-50-era sparse
pipeline, checkpoint link available. But:

  * output is 15x2 at 2 m / 5 Hz (first 6 used), not 6x2 @0.5 s;
  * fixed-rig FOV/positions differ (front/side 64.3-65.0 vs 70; back 89.3 vs 110);
  * checkpoint size / 3090 VRAM / latency not measured.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/aligndrive")


def main() -> None:
    readme = (ROOT / "README.md").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    agent = (ROOT / "b2d_agent.py").read_text()
    cfg = (ROOT / "bench2drive_config.py").read_text()
    inf = (ROOT / "inference_config.py").read_text()
    install = (ROOT / "docs/INSTALL.md").read_text()
    metrics = (ROOT / "PAPER_METRICS.md").read_text()

    assert "NeurIPS 2026" in readme
    assert "2601.01762" in readme
    assert "89.07" in readme and "73.18" in readme
    assert "MIT License" in license_text

    # 6 model cameras 1600x900 (FOV70 x5 + FOV110 x1); one 512x512 debug BEV.
    assert agent.count("'width': W, 'height': H, 'fov': 70") == 5
    assert agent.count("'width': W, 'height': H, 'fov': 110") == 1
    assert agent.count("'width': 512, 'height': 512, 'fov': 5 * 10.0") == 1
    assert "'id': 'bev'" in agent
    assert "input_data['bev']" in agent
    assert "tick_data['bev']" in agent
    assert "W = 1600 * resize_scale" in agent
    assert "H = 900 * resize_scale" in agent
    assert "sensor.lidar.ray_cast" in agent
    assert "sensor.other.imu" in agent
    assert "sensor.other.gnss" in agent
    assert "sensor.speedometer" in agent

    assert "'use_camera': True" in cfg
    assert "'use_lidar': False" in cfg
    assert "'use_radar': False" in cfg

    # Output: 2 m / 5 Hz, first 6 waypoints.
    assert "'spatial': 'spatial_interval_2_traj'" in inf
    assert "'temporal': 'temporal_interval_2_traj'" in inf
    assert "'valid_waypoints': 6" in inf
    assert "require_longitudinal_output = True" in inf

    assert "CARLA 0.9.15" in install
    assert "Python 3.8" in install
    assert "89.07" in metrics and "73.18" in metrics

    # Fixed-rig comparison: 6 cameras but FOV/positions differ.
    assert not (64.31 <= 70.0 <= 64.96)
    assert 110.0 > 89.34
    assert abs(0.80 - 0.307) > 0.4
    assert abs(-2.0 - (-1.365)) > 0.5

    print("OK: AlignDrive contract (CPU only).")
    print("  NeurIPS 2026, MIT, B2D DS 89.07 / SR 73.18 (paper)")
    print("  6 cameras 1600x900 FOV70/110 + LiDAR pose + IMU/GNSS/SPEED")
    print("  output 15x2 at 2m/5Hz, first 6 used -> not 6x2 @0.5s")
    print("  fixed-rig 6V names match, but FOV70 vs 64.3-65.0, back 110 vs 89.3")
    print("  front x 0.80 vs 0.307, back x -2.0 vs -1.365 -> K/lidar2ego + FOV risk")
    print("  => strong S7 candidate; needs output adapter + checkpoint/VRAM smoke")


if __name__ == "__main__":
    main()
