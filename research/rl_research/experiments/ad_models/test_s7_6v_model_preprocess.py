#!/usr/bin/env python3
"""CPU-only dispatcher check for the three S7 6V candidates.

Validates, per model:

  * camera order is resolved by name (HiP-AD swaps front-left/front-right);
  * K is scaled/cropped exactly once:
      SparseDriveV2: x0.44 inside agent, 704x384 final;
      AlignDrive/HiP-AD: x0.4 pipeline, 640x352 final;
  * lidar2cam transpose convention:
      SparseDriveV2/AlignDrive -> transposed;
      HiP-AD -> standard 4x4;
  * lidar2img shape: 3x4 vs 4x4.

No CARLA, no GPU, no weights, no model import.
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from s7_6v_model_preprocess import (  # noqa: E402
    MODEL_SPECS,
    preprocess_package,
)

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
REPOS = ROOT / "rl_research/repos/ad_models"
CAL = HERE / "sparsedrivev2_fixed_rig_calib.json"


def load_list_assignment(path: Path, name: str) -> list[str]:
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            value = ast.literal_eval(node.value)
            assert isinstance(value, list) and all(isinstance(v, str) for v in value)
            return value
    raise AssertionError(f"{name} not found in {path}")


def main() -> None:
    pkg = json.loads(CAL.read_text())
    source_order = list(pkg["camera_order"])
    assert source_order == [
        "CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
        "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT",
    ]

    source_orders = {
        "sparsedrivev2": load_list_assignment(
            REPOS / "sparsedrivev2/team_code/sparsedrive_b2d_agent.py", "CAMERAS"),
        "aligndrive": load_list_assignment(
            REPOS / "aligndrive/b2d_agent.py", "CAMERAS"),
        "hipad": load_list_assignment(
            REPOS / "hipad/b2d_agent.py", "CAMERA"),
    }
    for model, order in source_orders.items():
        assert MODEL_SPECS[model]["camera_order"] == order, model

    rows = []
    for model in ("sparsedrivev2", "aligndrive", "hipad"):
        out = preprocess_package(model, pkg)
        assert out["camera_order"] == source_orders[model]
        assert out["source_order"] == source_order

        expected_map = [
            0,
            source_order.index(source_orders[model][1]),
            source_order.index(source_orders[model][2]),
            3, 4, 5,
        ]
        assert out["order_map"] == expected_map, (model, out["order_map"], expected_map)

        for name in out["camera_order"]:
            cam = out["cameras"][name]
            Kf = cam["cam_intrinsic_final"]
            K_native = cam["cam_intrinsic_native"]
            L = cam["lidar2cam_standard"]
            L_agent = cam["lidar2cam_agent"]

            scale = MODEL_SPECS[model]["agent_k_scale"] * MODEL_SPECS[model]["pipeline_scale"]
            expected_K = K_native[:2, :] * scale
            expected_K[1, 2] -= out["crop_h"]
            assert np.allclose(Kf[:2, :], expected_K)
            assert np.allclose(
                Kf[1, 2],
                K_native[1, 2] * scale - out["crop_h"],
            )

            if model in ("sparsedrivev2", "aligndrive"):
                assert cam["lidar2img_final"].shape == (3, 4)
                assert np.allclose(L_agent, L.T)
                assert np.abs(L_agent - L).max() > 0.1
            else:
                assert cam["lidar2img_final"].shape == (4, 4)
                assert np.allclose(L_agent, L)
                assert np.abs(L_agent - L.T).max() > 0.1

            K4 = np.eye(4)
            K4[:3, :3] = Kf
            if cam["lidar2img_final"].shape == (4, 4):
                assert np.allclose(cam["lidar2img_final"], K4 @ L)
            else:
                assert np.allclose(cam["lidar2img_final"], (K4 @ L)[:3, :])

        front = out["cameras"]["CAM_FRONT"]["cam_intrinsic_final"]
        rows.append((
            model,
            out["order_map"],
            out["final_dim"],
            front[0, 0],
            front[1, 2],
            out["cameras"]["CAM_FRONT"]["lidar2img_final"].shape,
            "transposed" if out["lidar2cam_transpose"] else "standard",
        ))

    # HiP-AD is the only model that swaps front-left/front-right.
    assert rows[2][1] == [0, 2, 1, 3, 4, 5]
    assert rows[0][1] == rows[1][1] == [0, 1, 2, 3, 4, 5]

    print("OK: S7 6V model preprocessing dispatcher (CPU only).")
    print("  model            order_map          final     fx      cy    lidar2img  lidar2cam")
    for model, omap, dim, fx, cy, pshape, lform in rows:
        print(f"  {model:14s} {str(omap):18s} {dim[1]}x{dim[0]:<6d} {fx:7.2f} {cy:5.1f}  {pshape[0]}x{pshape[1]}      {lform}")
    print("  fixed-rig source order: CAM_FRONT, CAM_FRONT_RIGHT, CAM_FRONT_LEFT, ...")
    print("  HiP-AD order:           CAM_FRONT, CAM_FRONT_LEFT, CAM_FRONT_RIGHT, ...")
    print("  => resolve by name, then apply model-specific K/crop/transpose")


if __name__ == "__main__":
    main()
