#!/usr/bin/env python3
"""CPU-only check: SparseDriveV2 `bev` is visualization-only.

Upstream snapshot: `repos/ad_models/sparsedrivev2` (branch `bench2drive`,
commit `e42ea59d`). This test greps the planning/model/dataset files and the
visualizer to prove that the 512x512 RGB `bev` camera is consumed only by
`tools/visualization/bevcam_render.py`, never by the model or planning path.

Consequence: S7 does NOT need a new `ModelInput.bev_image` field or a 512x512
top-down camera. It only needs an isolated agent fork that:
  * disables the `bev` sensor when `bevcam_pred=False`;
  * guards `tick()` / `run_step()` so they do not read `input_data['bev']`.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/sparsedrivev2")
AGENT = ROOT / "team_code/sparsedrive_b2d_agent.py"
VIS = ROOT / "visualization/bevcam_render.py"
MODEL_DIRS = [ROOT / "model", ROOT / "projects"]

KEYS = ("bev_img", "bev2img", "bev_intrinsic", "bev_extrinsic")


def py_files(*dirs: Path) -> list[Path]:
    out: list[Path] = []
    for d in dirs:
        if d.exists():
            out.extend(sorted(d.rglob("*.py")))
    return out


def main() -> None:
    agent = AGENT.read_text()
    vis = VIS.read_text()
    visualize = (ROOT / "visualization/visualize.py").read_text()

    # 1) Full snapshot: only the agent and the BEV visualizer mention bev_img.
    hits = []
    for p in py_files(ROOT):
        text = p.read_text(errors="ignore")
        if "bev_img" in text:
            hits.append(p.relative_to(ROOT).as_posix())
    assert hits == ["team_code/sparsedrive_b2d_agent.py", "visualization/bevcam_render.py"], hits

    # 2) Model / dataset / config code never consumes the BEV image or its calibration.
    for p in py_files(*MODEL_DIRS):
        text = p.read_text(errors="ignore")
        for key in KEYS:
            assert key not in text, f"{key} unexpectedly referenced in {p}"

    # 3) BEVCamRender only touches bev_img when bevcam_pred is enabled.
    assert 'if self.plot_choices["bevcam_pred"]:' in vis
    assert 'image = data["bev_img"]' in vis
    assert "BEVCamRender(plot_choices)" in visualize

    # 4) Current agent still requires the sensor: needs an isolated guard.
    assert "bevcam_pred = True" in agent
    assert "bev = cv2.cvtColor(input_data['bev'][1][:, :, :3], cv2.COLOR_BGR2RGB)" in agent
    assert 'results["bev_img"] = tick_data["bev"]' in agent
    assert "if IS_BENCH2DRIVE:" in agent
    assert "'id': 'bev'" in agent
    assert 'results["bev2img"] = self.bev2img' in agent

    # 5) Simulate the minimal fork: no bev key -> no KeyError, no bev results.
    def tick_guard(input_data: dict, use_bev_cam: bool):
        bev = None
        if use_bev_cam:
            bev = input_data["bev"]
        return {"bev": bev}

    def result_guard(use_bev_cam: bool):
        out = {}
        if use_bev_cam:
            out["bev_img"] = "img"
            out["bev2img"] = "bev2img"
        return out

    assert tick_guard({}, False) == {"bev": None}
    assert result_guard(False) == {}
    assert tick_guard({"bev": "img"}, True) == {"bev": "img"}
    assert set(result_guard(True)) == {"bev_img", "bev2img"}

    # 6) BEV camera intrinsics are 512x512 FOV50 (visualization framing).
    fx = 548.993771650447
    fov = 2.0 * math.degrees(math.atan(256.0 / fx))
    assert abs(fov - 50.0) < 1e-6
    assert "512" in agent and "50.0" in agent  # width/height and fov=5*10.0

    print("OK: SparseDriveV2 bev is visualization-only (CPU only).")
    print("  bev_img references: agent + tools/visualization/bevcam_render.py only")
    print("  model/dataset/config: 0 references to bev_img/bev2img/bev_intrinsic/bev_extrinsic")
    print("  BEVCamRender gated by plot_choices['bevcam_pred']")
    print("  current agent still reads input_data['bev'] -> isolated fork must guard it")
    print(f"  BEV camera: 512x512, fx={fx:.3f}, FOV={fov:.1f} deg (visualization framing)")
    print("  => no ModelInput.bev_image / no 512x512 camera needed for planning")


if __name__ == "__main__":
    main()
