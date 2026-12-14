#!/usr/bin/env python3
"""CPU-only HiP-AD contract check.

HiP-AD (ICCV 2025, Apache-2.0) is a strong B2D fallback: DS 86.77 / SR 69.09,
6 cameras 1600x900 FOV70/110, direct GitHub-release checkpoint. But:

  * output is `plan_speed_5hz` (6x2 @5Hz = 1.2 s) + `plan_spat_2m`,
    not 6x2 @0.5 s (3 s);
  * fixed-rig FOV/positions differ (front/side 64.3-65.0 vs 70; back 89.3 vs 110);
  * env is torch1.13+cu117 / flash-attn2.7, different from AlignDrive/SparseDriveV2;
  * checkpoint size / 3090 VRAM / latency not measured.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/hipad")


def main() -> None:
    readme = (ROOT / "README.md").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    agent = (ROOT / "b2d_agent.py").read_text()
    cfg = (ROOT / "stage2_config.py").read_text()
    req = (ROOT / "requirements.txt").read_text()
    metrics = (ROOT / "PAPER_METRICS.md").read_text()

    assert "ICCV 2025" in readme
    assert "86.77" in readme and "69.09" in readme
    assert "hipad_stage2.pth" in readme
    assert "Apache License" in license_text

    # 6 model cameras 1600x900 FOV70/110 + LiDAR pose + 512x512 debug BEV.
    assert agent.count("'width': 1600, 'height': 900, 'fov': 70") == 5
    assert agent.count("'width': 1600, 'height': 900, 'fov': 110") == 1
    assert agent.count("'width': 512, 'height': 512, 'fov': 5 * 10.0") == 1
    assert "sensor.lidar" not in agent
    assert "sensor.radar" not in agent
    assert "sensor.other.imu" in agent
    assert "sensor.other.gnss" in agent
    assert "sensor.speedometer" in agent
    assert "waypoint_time=0.2" in agent
    assert "plan_speed_5hz" in agent
    assert "plan_spat_2m" in agent

    assert "fut_ts = 6" in cfg
    assert "ego_fut_ts = 6" in cfg
    assert "use_camera=True" in cfg
    assert "use_lidar=False" in cfg
    assert "use_radar=False" in cfg

    assert "torch==1.13.0+cu117" in readme
    assert "torchvision==0.14.0+cu117" in readme
    assert "CARLA 0.9.15" in readme
    assert "python=3.8" in readme
    assert "mmcv-full==1.7.1" in req
    assert "mmdet==2.28.2" in req
    assert "flash-attn==2.7.0.post2" in req

    # 6 x 0.2 s = 1.2 s, not 3 s.
    assert 6 * 0.2 < 3.0

    # Fixed-rig comparison.
    assert not (64.31 <= 70.0 <= 64.96)
    assert 110.0 > 89.34
    assert abs(0.80 - 0.307) > 0.4
    assert abs(-2.0 - (-1.365)) > 0.5

    assert "86.77" in metrics and "69.09" in metrics

    print("OK: HiP-AD contract (CPU only).")
    print("  ICCV 2025, Apache-2.0, B2D DS 86.77 / SR 69.09 (paper)")
    print("  6 cameras 1600x900 FOV70/110 + IMU/GNSS/SPEED; no LiDAR/radar")
    print("  output plan_speed_5hz (6x2 @5Hz = 1.2s) + plan_spat_2m")
    print("  env torch1.13+cu117 / flash-attn2.7 / CARLA0.9.15 / Python3.8")
    print("  fixed-rig FOV70 vs 64.3-65.0, back 110 vs 89.3 -> K/FOV risk")
    print("  => Apache-2.0 camera-only fallback; shorter horizon than AlignDrive")


if __name__ == "__main__":
    main()
