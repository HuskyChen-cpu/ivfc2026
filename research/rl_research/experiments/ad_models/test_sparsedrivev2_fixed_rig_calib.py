#!/usr/bin/env python3
"""CPU-only SparseDriveV2 vs fixed-rig camera calibration check.

SparseDriveV2's B2D agent hardcodes:
  * CAM_FRONT / FRONT_LEFT / FRONT_RIGHT / BACK_LEFT / BACK_RIGHT: FOV 70,
    K = 1142.51841, cx/cy = 800/450 at 1600x900;
  * CAM_BACK: FOV 110, K = 560.16603, cx/cy = 800/450 at 1600x900;
  * resize_scale = 0.44 -> 704x396, then final_dim 704x384.

The IVFC fixed-rig has the same six camera names, but:
  * front/side FOV ~64.3-65.0 (not 70);
  * back FOV ~89.3 (not 110);
  * K ~1266 front/side and ~809 back (not 1142/560);
  * different extrinsics and no 512x512 FOV50 `bev` camera.

So replacing `lidar2img` alone is not enough: the FOV distribution differs, and
`bev` must be synthesized. This test only checks the geometry contract.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path
import json
import math

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
RIG = ROOT / "sdk/ivfc_mkz_scene0061_rig.json"
CAL = ROOT / "rl_research/experiments/ad_models/fixed_rig_lidar2img.json"
AGENT = ROOT / "rl_research/repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py"

CAMERAS = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
           "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"]
SDV2_FOV = {"CAM_FRONT": 70, "CAM_FRONT_RIGHT": 70, "CAM_FRONT_LEFT": 70,
            "CAM_BACK": 110, "CAM_BACK_LEFT": 70, "CAM_BACK_RIGHT": 70}
SDV2_K = {"CAM_FRONT": 1142.51841, "CAM_FRONT_RIGHT": 1142.51841,
          "CAM_FRONT_LEFT": 1142.51841, "CAM_BACK": 560.16603,
          "CAM_BACK_LEFT": 1142.51841, "CAM_BACK_RIGHT": 1142.51841}


def fov_from_k(k: list[list[float]], width: int) -> float:
    fx = float(k[0][0])
    return math.degrees(2.0 * math.atan(width / (2.0 * fx)))


def main() -> None:
    rig = json.loads(RIG.read_text())
    cal = json.loads(CAL.read_text())
    agent = AGENT.read_text()

    assert set(CAMERAS) <= set(rig["sensors"])
    assert set(CAMERAS) == set(cal)
    for name in CAMERAS:
        assert rig["sensors"][name]["type"] == "camera"
        assert rig["sensors"][name]["camera"]["output_image_size"] == [1600, 900]
        assert len(cal[name]["lidar2img"]) == 3
        assert len(cal[name]["lidar2img"][0]) == 4

    assert "resize_scale = 0.44" in agent
    assert "'width': W, 'height': H, 'fov': 70" in agent
    assert "'width': W, 'height': H, 'fov': 110" in agent
    assert "'id': 'bev'" in agent and "'width': 512, 'height': 512" in agent

    rows = []
    for name in CAMERAS:
        cam = rig["sensors"][name]["camera"]
        k = cal[name]["K"]
        fov = float(cam["fov_only"]["attributes"]["fov"])
        fx = float(k[0][0])
        fov_k = fov_from_k(k, 1600)
        assert abs(fov - fov_k) < 1.0, (name, fov, fov_k)
        rows.append((name, fov, SDV2_FOV[name], fx, SDV2_K[name], fx * 0.44))

    # Front/side are all ~64-65 vs 70; back is ~89 vs 110.
    for name, fov, sdv2_fov, fx, sdv2_fx, fx_resized in rows:
        if name == "CAM_BACK":
            assert 88.0 < fov < 91.0
            assert fov < sdv2_fov - 15.0
            assert fx > sdv2_fx * 1.3
        else:
            assert 63.0 < fov < 67.0
            assert fov < sdv2_fov - 3.0
            assert fx > sdv2_fx * 1.05
        assert fx_resized > 500.0 if name != "CAM_BACK" else fx_resized > 340.0

    # SparseDriveV2 adds a synthetic bev camera; the fixed-rig JSON has none.
    assert "bev" not in rig["sensors"]
    assert "'id': 'bev'" in agent

    print("OK: SparseDriveV2 fixed-rig calibration check (CPU only).")
    print("  camera names: 6/6 match; order can be remapped by name")
    print("  name              fixed FOV   SDV2 FOV   fixed fx   SDV2 fx   fx*0.44")
    for name, fov, sdv2_fov, fx, sdv2_fx, fx_resized in rows:
        print(f"  {name:16s} {fov:9.2f} {sdv2_fov:10d} {fx:10.2f} {sdv2_fx:9.2f} {fx_resized:9.2f}")
    print("  => replace lidar2img/K, accept FOV shift, and synthesize bev; not a drop-in")


if __name__ == "__main__":
    main()
