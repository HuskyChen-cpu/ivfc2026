#!/usr/bin/env python3
"""CPU-only DeLL contract check (code + paper).

DeLL (ECCV 2026, MIT) is built on CARLA Garage/TransFuser++ and uses **1 front
camera (1024x512, FOV110) + LiDAR** at (0,0,2.5), yaw -90. Fixed-rig is 6V
1600x900 FOV64-89 + LiDAR at a different pose, so DeLL is not a drop-in.

It has no final B2D checkpoint release; the README provides a pretrained
backbone + mini dataset and a training script. Paper-reported inference is
1.69 GB / 26.29 ms, which is an attractive efficiency reference.

No CARLA, GPU, weights, or network.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/dell")
FACTS = ROOT / "FACTS.json"


def main() -> None:
    d = json.loads(FACTS.read_text())
    cfg = (ROOT / "core_team_code_config.py").read_text()
    sensor = (ROOT / "team_code_sensor_agent.py").read_text()
    readme = (ROOT / "README.md").read_text()

    assert d["method"] == "DeLL"
    assert d["venue"] == "ECCV 2026"
    assert d["arxiv"] == "2603.14354"
    assert d["license"].startswith("MIT")
    assert "final B2D checkpoint" in d["checkpoint"]
    assert "not found" in d["checkpoint"]

    # Sensor contract from the local source snapshot.
    assert "self.camera_pos = [-1.5, 0.0, 2.0]" in cfg
    assert "self.camera_width = 1024" in cfg
    assert "self.camera_height = 512" in cfg
    assert "self.camera_fov = 110" in cfg
    assert "self.cropped_height = 384" in cfg
    assert "self.cropped_width = 1024" in cfg
    assert "self.lidar_pos = [0.0, 0.0, 2.5]" in cfg
    assert "self.lidar_rot = [0.0, 0.0, -90.0]" in cfg
    assert "self.lidar_points_per_second = 600000" in cfg
    assert "for camera_pos in ['front']" in sensor
    assert sensor.count("'type': 'sensor.camera.rgb'") == 1
    assert "'type': 'sensor.lidar.ray_cast'" in sensor

    # Metrics / efficiency.
    full = d["b2d_full"]
    life = d["b2d_lifelong"]
    assert full == {"ds": 86.86, "sr": 68.63, "multi_ability": 68.90}
    assert life == {"ds": 74.69, "sr": 50.73, "multi_ability": 52.08}
    eff = d["efficiency_paper"]
    assert eff["vram_gb"] == 1.69 and eff["forward_ms"] == 26.29
    assert eff["forward_ms"] < 100.0 and eff["vram_gb"] < 24.0

    comp = d["comparison"]
    assert comp["DeLL"]["ds"] > comp["HiP-AD"]["ds"]
    assert comp["DeLL"]["sr"] < comp["HiP-AD"]["sr"]
    assert comp["DeLL"]["ds"] < comp["SparseDriveV2"]["ds"]
    assert comp["DeLL"]["sr"] < comp["AlignDrive"]["sr"]

    assert "Dell_material" in readme and "latest.pth" in readme
    assert "Google Drive" in readme

    print("OK: DeLL contract (CPU only).")
    print("  ECCV 2026, MIT; built on CARLA Garage/TransFuser++")
    print(f"  B2D full-data: {full['ds']:.2f}/{full['sr']:.2f} (multi-ability {full['multi_ability']:.2f})")
    print(f"  B2D lifelong:  {life['ds']:.2f}/{life['sr']:.2f}")
    print("  sensor: 1 camera 1024x512 FOV110 + LiDAR at (0,0,2.5), yaw -90")
    print(f"  paper inference: {eff['vram_gb']:.2f} GB / {eff['forward_ms']:.2f} ms (<100 ms)")
    print("  no final B2D checkpoint release; training script only")
    print("  fixed-rig 6V 1600x900 FOV64-89 + LiDAR (-0.45,0,1.81) yaw~0 -> not a drop-in")
    print("  => watchlist / efficiency reference; not S7")


if __name__ == "__main__":
    main()
