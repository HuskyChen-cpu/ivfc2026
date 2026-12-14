#!/usr/bin/env python3
"""CPU-only SpaceDrive / BEVDriver contract check.

SpaceDrive (CVPR 2026, MIT) claims Bench2Drive DS 78.02, but the public repo is
nuScenes open-loop code only: no leaderboard/team_code/CARLA agent. BEVDriver
(IROS 2025, Apache-2.0) is CARLA closed-loop but on CARLA 0.9.10.1 / LangAuto,
with 4 cameras FOV100 + 1 LiDAR; not Bench2Drive and not fixed-rig compatible.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models")
SPACE = ROOT / "spacedrive"
BEV = ROOT / "bevdriver"


def main() -> None:
    space_readme = (SPACE / "README.md").read_text()
    space_license = (SPACE / "LICENSE").read_text()
    space_tree = (SPACE / "tree_paths.txt").read_text()
    space_train = (SPACE / "docs/train_test.md").read_text()
    space_env = (SPACE / "docs/env_setup.md").read_text()

    assert "MIT License" in space_license
    assert "CVPR 2026" in space_readme
    assert "2512.10719" in space_readme
    assert "78.02" in space_readme
    assert "Bench2Drive" in space_readme
    assert "LLaVA-1.5-7B" in space_readme
    assert "Qwen2.5-VL-7B" in space_readme

    # Public repo is nuScenes only: no CARLA/B2D agent paths.
    lower_tree = space_tree.lower()
    for forbidden in ("leaderboard", "team_code", "bench2drive", "carla"):
        assert forbidden not in lower_tree, forbidden
    assert "nuscenes" in space_train.lower()
    assert "carla" not in space_train.lower()
    assert "python=3.9" in space_env
    assert "torch==2.1.1" in space_env
    assert "mmcv-full==1.7.2" in space_env

    bev_readme = (BEV / "README.md").read_text()
    bev_license = (BEV / "LICENSE").read_text()
    bev_agent = (BEV / "bevdriver_agent.py").read_text()
    bev_setup = (BEV / "setup_carla.sh").read_text()

    assert "Apache License" in bev_license
    assert "IROS 2025" in bev_readme
    assert "Carla 0.9.10.1" in bev_readme
    assert "LangAuto" in bev_readme
    assert "Llama-7b" in bev_readme
    assert "CARLA_0.9.10.1" in bev_setup
    assert "bench2drive" not in bev_readme.lower()

    # Sensor contract: 4 cameras FOV100 + 1 LiDAR, no radar.
    assert bev_agent.count('"type": "sensor.camera.rgb"') == 4
    assert bev_agent.count('"type": "sensor.lidar.ray_cast"') == 1
    assert '"fov": 100' in bev_agent
    assert '"width": 1200' in bev_agent
    assert '"height": 900' in bev_agent
    assert '"width": 400' in bev_agent
    assert '"height": 300' in bev_agent
    assert "radar" not in bev_agent.lower()

    # Fixed-rig: 6 cameras, 1600x900, front/side FOV 64.31-64.96.
    fixed_cams = 6
    fixed_fov = (64.31, 64.96)
    assert fixed_cams != 4
    assert not (fixed_fov[0] <= 100.0 <= fixed_fov[1])
    assert 100.0 > fixed_fov[1]

    print("OK: SpaceDrive / BEVDriver contract (CPU only).")
    print("  SpaceDrive: CVPR 2026, MIT, 7B VLM, B2D paper DS 78.02")
    print("  SpaceDrive public repo: nuScenes open-loop only; no CARLA/team_code/B2D agent")
    print("  SpaceDrive env: Python3.9 + torch2.1.1 + mmcv-full1.7.2 + CUDA11.8")
    print("  BEVDriver: IROS 2025, Apache-2.0, CARLA 0.9.10.1, LangAuto, Llama-7B")
    print("  BEVDriver sensors: 4 cameras FOV100 (1200x900 front, 400x300 side/rear) + 1 LiDAR")
    print("  fixed-rig: 6 cameras 1600x900 FOV64.31-64.96 + 1 LiDAR -> not drop-in")
    print("  => both watchlist; neither is an S7 priority without a B2D agent/port")


if __name__ == "__main__":
    main()
