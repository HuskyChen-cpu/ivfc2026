#!/usr/bin/env python3
"""CPU-only SparseDriveV2 `bev` gap check.

SparseDriveV2's Bench2Drive agent adds a synthetic RGB camera:
  * 512x512, FOV50, at z=50, pitch=-90, id='bev'.

The fixed-rig JSON has no `bev` sensor. The IVFC SDK has two BEV utilities:
  * `ivfc_bev.py`: (6, 256, 256) float32 occupancy/depth/valid channels;
  * `bev.py` / `BEVConfig`: 256x256, 4 px/m, 1-channel LiDAR histogram.

Neither is a 512x512 RGB image. So SparseDriveV2's `bev` is not a rename of an
existing SDK output; it needs a new renderer or a model branch change.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
AGENT = ROOT / "rl_research/repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py"
RIG = ROOT / "sdk/ivfc_mkz_scene0061_rig.json"
IVFC_BEV = ROOT / "sdk/examples/ivfc_agent/ivfc_bev.py"
LIDAR_BEV = ROOT / "sdk/examples/ivfc_agent/bev.py"
CONTRACTS = ROOT / "sdk/examples/ivfc_agent/contracts.py"


def main() -> None:
    agent = AGENT.read_text()
    rig = json.loads(RIG.read_text())
    ivfc_bev = IVFC_BEV.read_text()
    lidar_bev = LIDAR_BEV.read_text()
    contracts = CONTRACTS.read_text()

    assert "if IS_BENCH2DRIVE:" in agent
    assert "'id': 'bev'" in agent
    assert "'width': 512, 'height': 512" in agent
    assert "'fov': 5 * 10.0" in agent
    assert "'x': 0.0, 'y': 0.0, 'z': 50.0" in agent
    assert "'pitch': -90.0" in agent

    assert "bev" not in rig["sensors"]
    assert "512" not in lidar_bev

    assert "IVFC_BEV_SHAPE = (6, 256, 256)" in ivfc_bev
    assert "'camera_occupancy', 'camera_depth', 'camera_valid'" in ivfc_bev
    assert "float32" in ivfc_bev

    assert "default 256 x 256 at 4 px/m" in lidar_bev
    assert "class BEVConfig" in contracts
    assert "pixels_per_meter: float = 4.0" in contracts
    assert "radar_channels: int = 1" in contracts

    # The shapes/semantics are incompatible: 512x512 RGB uint8 vs
    # 256x256 6-channel float occupancy.
    print("OK: SparseDriveV2 BEV gap (CPU only).")
    print("  SparseDriveV2 bev: 512x512 RGB FOV50 at z=50")
    print("  fixed-rig: no bev sensor")
    print("  SDK ivfc_bev: (6,256,256) float32 occupancy/depth/valid, not RGB")
    print("  SDK lidar BEV: 256x256 1ch histogram, not 512x512 RGB")
    print("  => need a new 512x512 RGB BEV renderer or retrain without bev")


if __name__ == "__main__":
    main()
