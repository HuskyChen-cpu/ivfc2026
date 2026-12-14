#!/usr/bin/env python3
"""CPU-only SparseDriveV2 `bev` interface gap (historical).

SparseDriveV2's agent requests a 512x512 RGB top-down `bev` camera (FOV50,
z=50, pitch=-90). The S7 `ModelInput` has:
  * `bev_rgb`: front RGB, full resolution, encoded as [384,1024,3] for the
    AutoMoT BEV encoder;
  * `lidar_bev`: (C,256,256) float32;
  * `ivfc_bev_grid`: (6,256,256) float32 occupancy/depth/valid.

None is a 512x512 RGB top-down image, so a naive port would need a new field.
**Round 88 correction**: the model never consumes `bev_img`; it is only used
by `BEVCamRender`. Disable `bevcam_pred` and guard `input_data['bev']` in an
isolated agent fork instead of extending ModelInput. See
`test_sparsedrivev2_bev_vis_only.py`.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
CONTRACTS = ROOT / "sdk/examples/ivfc_agent/contracts.py"
REMOTE = ROOT / "sdk/examples/ivfc_agent/models/remote_backend.py"
AGENT = ROOT / "rl_research/repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py"


def main() -> None:
    contracts = CONTRACTS.read_text()
    remote = REMOTE.read_text()
    agent = AGENT.read_text()

    assert "bev_rgb: np.ndarray | None" in contracts
    assert "current front RGB, full resolution" in contracts
    assert "lidar_bev: np.ndarray | None" in contracts
    assert "ivfc_bev_grid: np.ndarray | None" in contracts
    assert "(6,256,256)" in contracts
    assert "bev_image" not in contracts
    assert "bev_camera" not in contracts

    assert '"bev_rgb":       {"format": "PNG", "shape": [384,1024,3]' in remote
    assert '"lidar_bev":     {"format": "raw", "shape": [1,256,256]' in remote
    assert "bev_pre_cropped" in remote

    assert "'id': 'bev'" in agent
    assert "'width': 512, 'height': 512" in agent
    assert "'fov': 5 * 10.0" in agent
    assert "'x': 0.0, 'y': 0.0, 'z': 50.0" in agent
    assert "'pitch': -90.0" in agent

    # Interface mismatch: front 384x1024 RGB vs top-down 512x512 RGB.
    assert (384, 1024) != (512, 512)
    assert "bev_image" not in contracts

    print("OK: SparseDriveV2 BEV interface gap (CPU only, historical).")
    print("  ModelInput.bev_rgb = front RGB [384,1024,3] for AutoMoT BEV encoder")
    print("  ModelInput.ivfc_bev_grid = (6,256,256) occupancy")
    print("  no top-down 512x512 RGB field")
    print("  Round 88: bev is visualization-only; no new field/camera needed for planning")


if __name__ == "__main__":
    main()
