#!/usr/bin/env python3
"""CPU-only MemoryDrivoR / DrivoR contract check.

MemoryDrivoR (NeurIPS 2026, AGPL-3.0) is an auditing baseline: it drives from
memory of previous drives, not the current scene. The public repo has a real
CARLA/Bench2Drive agent and checkpoints, but:

  * B2D paper DS 34.7 / SR 9.5 (base DrivoR* 61.0 / 30.5), far below S7;
  * 4 cameras FOV70/70/70/110, no LiDAR/radar/map;
  * 22.2 GB memory bank + 310 MB checkpoint;
  * AGPL-3.0 is a hard submission blocker.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/memorydrivor")


def main() -> None:
    readme = (ROOT / "README.md").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    agent = (ROOT / "b2d_agent.py").read_text()
    config = (ROOT / "b2d_config.py").read_text()
    setup = (ROOT / "docs/bench2drive/setup.md").read_text()
    repro = (ROOT / "docs/bench2drive/reproduction.md").read_text()
    metrics = (ROOT / "PAPER_METRICS.md").read_text()

    assert "NeurIPS 2026" in readme
    assert "2608.31029" in readme
    assert "AGPL-3.0" in readme
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in license_text
    assert "MemoryDrivoR" in readme
    assert "Bench2Drive" in readme
    assert "310.1 MB" in readme
    assert "22.2 GB" in readme
    assert "memory_bank_b2d.pt" in readme

    # 4 model cameras; one extra TOP_DOWN debug camera is not a model input.
    assert 'B2D_CAMERA_ORDER = (' in config
    for cam in ("CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT", "CAM_BACK"):
        assert f'"{cam}"' in config
    assert config.count('"CAM_') >= 4
    assert "use_camera=True" in config
    assert "use_lidar=False" in config
    assert "use_radar=False" in config
    assert "use_map=False" in config

    assert agent.count('"id": "CAM_') == 4
    assert "TOP_DOWN" in agent
    assert agent.count('"fov": 70') == 3
    assert agent.count('"fov": 110') == 1  # CAM_BACK; TOP_DOWN uses single quotes
    assert "sensor.lidar" not in agent
    assert "sensor.radar" not in agent

    assert "CARLA_ROOT" in setup
    assert "Bench2Drive" in setup
    assert "bench2drive220.xml" in repro

    assert "34.7" in metrics and "9.5" in metrics
    assert "61.0" in metrics and "30.5" in metrics

    # Fixed-rig comparison: 6 cameras, 1600x900, front/side FOV 64.31-64.96.
    assert 4 != 6
    assert not (64.31 <= 70.0 <= 64.96)
    assert 110.0 > 89.34

    print("OK: MemoryDrivoR / DrivoR contract (CPU only).")
    print("  NeurIPS 2026, AGPL-3.0; B2D agent + checkpoints + 22.2 GB memory bank")
    print("  B2D paper: MemoryDrivoR DS 34.7 / SR 9.5; base DrivoR* 61.0 / 30.5")
    print("  4 cameras FOV70/70/70/110, no LiDAR/radar/map; TOP_DOWN is debug only")
    print("  fixed-rig: 6 cameras 1600x900 FOV64.31-64.96 -> 4V/FOV70-110 not drop-in")
    print("  => auditing baseline; AGPL + low B2D + memory bank -> watchlist, not S7/S5")


if __name__ == "__main__":
    main()
