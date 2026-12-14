#!/usr/bin/env python3
"""CPU-only check of UniDriveVLA's B2D agent contract.

UniDriveVLA (Xiaomi/HUST, arXiv 2604.02190) is a Qwen3-VL-2B Mixture-of-
Transformers VLA with three experts (understanding/perception/planning).

This snapshot includes README/LICENSE + the B2D agent. Key facts:
  * 6 cameras, 1600x900, FOV70/110, `bev` pseudo-camera;
  * hardcoded `lidar2img/lidar2cam`, 6V interface like ORION/MindDrive;
  * target_point removed: trajectory endpoint used as a dummy PID target;
  * B2D DS 78.37 / SR 51.82 / Efficiency 198.86 / Comfort 11.78;
  * Apache-2.0.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/unidrivevla")
README = REPO / "README.md"
LICENSE = REPO / "LICENSE.txt"
AGENT = REPO / "team_code/unidrivevla_b2d_agent.py"


def main() -> None:
    readme = README.read_text()
    agent = AGENT.read_text()
    license_text = LICENSE.read_text()

    assert "Qwen3-VL-2B" in readme
    assert "Mixture-of-Transformers" in readme
    assert "78.37" in readme and "51.82" in readme
    assert "198.86" in readme and "11.78" in readme
    assert "Apache License" in license_text

    for cam in ("CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT",
                "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"):
        assert f"'id': '{cam}'" in agent
    assert "'width': 1600" in agent and "'height': 900" in agent
    assert "'fov': 70" in agent and "'fov': 110" in agent
    assert "self.lidar2img" in agent and "self.lidar2cam" in agent
    assert "target_point removed" in agent
    assert "dummy_target = pred_temp_traj[-1]" in agent
    assert "pred_temp_traj" in agent and "pred_spat_traj" in agent

    print("OK: UniDriveVLA B2D contract (CPU only).")
    print("  Qwen3-VL-2B MoT 3 experts; Apache-2.0")
    print("  B2D DS 78.37 / SR 51.82 / Efficiency 198.86 / Comfort 11.78")
    print("  6 cameras 1600x900 FOV70/110 + bev + lidar2img/lidar2cam")
    print("  target_point removed; dummy_target = pred_temp_traj[-1]")
    print("  lower DS/SR than SafeDriveVLA/Orion-Lite/MindDrive; 6V interface gap")


if __name__ == "__main__":
    main()
