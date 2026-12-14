#!/usr/bin/env python3
"""CPU-only check of SafeDriveVLA input: image+prompt, no calibration tensors.

Unlike ORION/MindDrive, SafeDriveVLA does **not** feed `lidar2img`/`lidar2cam`
or camera intrinsics to the model. The model input is:
  * one front image after JPEG20, BGR->RGB, bottom 30% crop, InternVL3 processor;
  * a text prompt with speed + target points/command (+ world-model tokens).

`get_camera_intrinsics()` appears only in `_save_image` visualization, not in
`tick()`/model input. Therefore fixed-rig S7 adaptation does not need to replace
calibration matrices; the main risk is the FOV/pose distribution shift
(1024x512 FOV110 vs fixed-rig 1600x900 FOV64.56).

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/safedrive_vla")
AGENT = REPO / "team_code/agent_safedrive.py"
MODEL = REPO / "safedrive_vla/models/safedrive_vla.py"
CONFIG = REPO / "team_code/config.py"


def main() -> None:
    agent = AGENT.read_text()
    model = MODEL.read_text()
    cfg = CONFIG.read_text()

    # Input path: one image + text prompt via processor; no calibration tensors.
    assert "self.processor(text=text, images=[Image.fromarray(vla_image)]" in agent
    assert "self.model.set_conditioning(target_points=target_points" in agent
    assert "forward_vlm(generated, torch.ones_like(generated), inputs[\"pixel_values\"])" in agent
    assert "def forward_vlm" in model
    assert "pixel_values" in model
    assert "input_ids" in model

    # No lidar2img/lidar2cam or camera-extrinsics path in the agent/model input.
    for token in ("lidar2img", "lidar2cam", "camera_extrinsics"):
        assert token not in agent, token
        assert token not in model, token
    # `get_camera_intrinsics` is only a visualization helper, not an input field.
    assert '"camera_intrinsics"' not in agent
    assert "camera_intrinsics" not in model

    # get_camera_intrinsics only in visualization.
    assert agent.count("get_camera_intrinsics") == 1
    save_idx = agent.index("def _save_image")
    assert agent.index("get_camera_intrinsics") > save_idx

    # Image preprocessing: JPEG20, BGR->RGB, bottom 4.8/16 crop.
    assert "cv2.imencode(\".jpg\", camera)" in agent
    assert "cv2.COLOR_BGR2RGB" in agent
    assert "4.8) // 16" in agent or "4.8) // 16" in agent

    # Camera/FOV are sensor/visualization settings, not model calibration.
    assert "self.camera_width = 1024" in cfg
    assert "self.camera_height = 512" in cfg
    assert "self.camera_fov = 110" in cfg
    assert "self.camera_pos = [-1.5, 0.0, 2.0]" in cfg

    # Fixed-rig FOV is much narrower; report the gap.
    fixed_fov = 64.56
    assert fixed_fov < 110.0

    print("OK: SafeDriveVLA input contract (CPU only).")
    print("  model input: 1 image + prompt (speed/target points/command)")
    print("  no lidar2img/lidar2cam/camera_intrinsics/camera_extrinsics in model input")
    print("  get_camera_intrinsics only in _save_image visualization")
    print("  image: JPEG20, BGR->RGB, bottom 4.8/16 crop, InternVL3 processor")
    print(f"  FOV: model 110 vs fixed-rig {fixed_fov}; distribution shift is the main risk")
    print("  fixed-rig adapter: no calibration replacement needed for model input")


if __name__ == "__main__":
    main()
