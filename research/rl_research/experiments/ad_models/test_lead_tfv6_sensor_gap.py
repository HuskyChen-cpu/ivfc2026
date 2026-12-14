#!/usr/bin/env python3
"""CPU-only LEAD/TFv6 vs fixed-rig sensor-rig gap.

LEAD/TFv6 expects:
  * 2 LiDARs at the same position, yaw -90 and -270 (two 180-deg-ish scans);
  * 4 radars at x=+2.6 (front) / -2.6 (rear), z=0.60, yaw -45/45/135/225.

IVFC fixed-rig has:
  * 1 LIDAR_TOP at x=-0.45, z=1.81, yaw -0.12;
  * 5 radars at different x/y/z/yaw.

This is not a drop-in S7 student. LEAD as an S5 teacher is different: its
control is privileged BEV/scenario-based, so sensor-rig mismatch does not
invalidate teacher data collection.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026")
CFG = ROOT / "PCLA/pcla_agents/transfuserv6/lead/common/config_base.py"
RIG = ROOT / "Open_Docker/sdk/ivfc_mkz_scene0061_rig.json"


def main() -> None:
    cfg = CFG.read_text()
    rig = json.loads(RIG.read_text())

    assert "use_two_lidars = True" in cfg
    assert "return [0.0, 0.0, 2.5]" in cfg
    assert "return [0.0, 0.0, -90.0]" in cfg
    assert "return [0.0, 0.0, -270.0]" in cfg
    assert "num_radar_sensors = 4" in cfg
    assert '"pos": [2.6, 0, 0.60]' in cfg
    assert '"pos": [-2.6, 0, 0.60]' in cfg
    assert '"rot": [0.0, 0.0, -45.0]' in cfg
    assert '"rot": [0.0, 0.0, 45.0]' in cfg
    assert '"rot": [0.0, 0.0, 135]' in cfg
    assert '"rot": [0.0, 0.0, 225]' in cfg

    lidars = [n for n, s in rig["sensors"].items() if s["type"] == "lidar"]
    radars = [n for n, s in rig["sensors"].items() if s["type"] == "radar"]
    assert lidars == ["LIDAR_TOP"]
    assert len(radars) == 5
    lidar = rig["sensors"]["LIDAR_TOP"]
    assert lidar["actor_location_m"][0] < 0
    assert abs(lidar["carla_rotation_deg"]["yaw"] + 0.1247) < 0.01
    radar_x = sorted(round(rig["sensors"][n]["actor_location_m"][0], 3) for n in radars)
    assert radar_x == [-1.956, -1.956, 1.028, 1.028, 2.018]

    # 2 LiDAR vs 1, 4 radar vs 5, different poses.
    assert "use_two_lidars = True" and len(lidars) == 1
    assert "num_radar_sensors = 4" and len(radars) == 5
    assert abs(float(lidar["carla_rotation_deg"]["yaw"]) - (-90.0)) > 80.0

    print("OK: LEAD/TFv6 sensor-rig gap (CPU only).")
    print("  LEAD: 2 LiDAR @ [0,0,2.5], yaw -90/-270")
    print(f"  fixed: {len(lidars)} {lidars[0]} @ {lidar['actor_location_m']}, yaw {lidar['carla_rotation_deg']['yaw']:.2f}")
    print("  LEAD: 4 radar @ x=+/-2.6, z=0.60, yaw -45/45/135/225")
    print(f"  fixed: {len(radars)} radar @ x={radar_x}")
    print("  => not a drop-in S7 student; duplicate/merge LiDAR + radar remap or retrain")


if __name__ == "__main__":
    main()
