#!/usr/bin/env python3
"""CPU-only check of SparseDriveV2 fixed-rig preprocessing / agent patch order.

Two verified traps:

1. The B2D agent's `lidar2ego` is in the B2D LiDAR frame (x=left, y=forward),
   not the CARLA LiDAR frame. The hardcoded B2D matrix equals
   `T_ego_from_lidar_carla(-0.39, 0, 1.84) @ C`, where C is a +90 deg axis
   conversion. Assigning the raw fixed-rig `lidar2ego` (near identity) rotates
   the scene by 90 deg.
2. `cam_intrinsic` is scaled by 0.44 inside the agent `__init__`. Assigning the
   native 1600x900 K afterwards is a 1/0.44 projection error; the model input is
   704x396 -> 704x384 (12 px bottom crop), not 1600x900.

No CARLA, no GPU, no weights, no model import.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from sparsedrivev2_fixed_rig_preprocess import (  # noqa: E402
    B2D_LIDAR_FROM_CARLA,
    CROP_H,
    FINAL_DIM,
    RESIZE_SCALE,
    build_lidar2img,
    prepare_package,
    scale_intrinsic,
)

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
REPO = ROOT / "rl_research/repos/ad_models/sparsedrivev2"
CAL = HERE / "sparsedrivev2_fixed_rig_calib.json"


def project(P: np.ndarray, X: np.ndarray) -> np.ndarray:
    q = P @ X
    return q[:2] / q[2]


def main() -> None:
    pkg = json.loads(CAL.read_text())
    prepared = prepare_package(pkg)
    C = B2D_LIDAR_FROM_CARLA

    # --- source constants -------------------------------------------------
    agent_src = (REPO / "team_code/sparsedrive_b2d_agent.py").read_text()
    config_src = (REPO / "projects/configs/sparsedrive_stage2.py").read_text()
    assert "resize_scale = 0.44" in agent_src
    assert "left2right[1,1] = -1" in agent_src
    assert "input_shape = (704, 384)" in config_src
    assert RESIZE_SCALE == 0.44 and FINAL_DIM == (384, 704) and CROP_H == 12

    # --- B2D lidar2ego is CARLA pose @ C ---------------------------------
    b2d_lidar2ego = np.array([
        [0.0, 1.0, 0.0, -0.39],
        [-1.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 1.84],
        [0.0, 0.0, 0.0, 1.0],
    ])
    carla_lidar2ego = np.array([
        [1.0, 0.0, 0.0, -0.39],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 1.84],
        [0.0, 0.0, 0.0, 1.0],
    ])
    diff = np.abs(carla_lidar2ego @ C - b2d_lidar2ego).max()
    assert diff < 1e-9, diff

    # Fixed-rig lidar2ego @ C: rotation ~ C, translation preserved.
    fixed_l2e = prepared["lidar2ego"]
    assert np.allclose(fixed_l2e[:3, :3], C[:3, :3], atol=0.03)
    assert np.allclose(
        fixed_l2e[:3, 3], [-0.4498847163, 0.0, 1.8067544496], atol=2e-6
    )

    # Raw fixed-rig lidar2ego is near identity -> 90 deg wrong for the agent.
    raw_l2e = np.asarray(pkg["lidar2ego"], dtype=np.float64)
    assert np.linalg.norm(raw_l2e[:3, :3] - C[:3, :3]) > 1.0
    p_fwd = np.array([0.0, 20.0, 0.0, 1.0])  # 20 m forward in B2D lidar frame
    ego_ok = fixed_l2e @ p_fwd
    ego_bad = raw_l2e @ p_fwd
    assert ego_ok[0] > 19.0 and abs(ego_ok[1]) < 0.1
    assert abs(ego_bad[0]) < 1.0 and ego_bad[1] > 19.0

    # --- K scale + crop ---------------------------------------------------
    native_h, native_w = 900, 1600
    resized_w = int(native_w * RESIZE_SCALE)
    resized_h = int(native_h * RESIZE_SCALE)
    assert (resized_w, resized_h) == (704, 396)
    assert resized_h - CROP_H == FINAL_DIM[0] == 384

    for name in prepared["camera_order"]:
        cam = prepared["cameras"][name]
        K = cam["cam_intrinsic_native"]
        Kr = cam["cam_intrinsic_resized"]
        Kf = cam["cam_intrinsic_final"]
        assert np.allclose(Kr[:2, :], K[:2, :] * RESIZE_SCALE)
        assert np.allclose(Kr[:2, 2], [352.0, 198.0])
        assert np.allclose(Kf[1, 2], 186.0)
        assert np.allclose(
            cam["lidar2img_final"],
            build_lidar2img(Kf, cam["lidar2cam_standard"]),
        )
        assert np.allclose(cam["lidar2cam_agent"], cam["lidar2cam_standard"].T)

    # --- FOV/fx differences vs the B2D hardcoded K ------------------------
    b2d_fx = {"CAM_BACK": 560.16603057}
    ratios = {}
    for name in prepared["camera_order"]:
        fx = prepared["cameras"][name]["cam_intrinsic_native"][0, 0]
        fx_b2d = b2d_fx.get(name, 1142.51841) * RESIZE_SCALE
        ratios[name] = (fx * RESIZE_SCALE) / fx_b2d
    assert ratios["CAM_FRONT"] > 1.10
    assert ratios["CAM_BACK"] > 1.44

    # --- projection: B2D LiDAR frame needs @ C ---------------------------
    front = prepared["cameras"]["CAM_FRONT"]
    p_b2d = np.array([10.0, 20.0, 0.0, 1.0])  # 10 m left, 20 m forward
    u_ok = project(front["lidar2img_final"], p_b2d)

    # Deliberately skip C: use the CARLA-convention lidar2cam on B2D coords.
    raw_l2c = np.asarray(pkg["cameras"]["CAM_FRONT"]["lidar2cam"], dtype=np.float64)
    P_raw = build_lidar2img(front["cam_intrinsic_final"], raw_l2c)
    u_bad = project(P_raw, p_b2d)
    assert abs(u_bad[0] - u_ok[0]) > 1000.0, (u_bad, u_ok)

    # --- projection: native K after the 0.44 scale is wrong --------------
    L_std = front["lidar2cam_standard"]
    X_lidar = np.linalg.inv(L_std) @ np.array([5.0, 0.0, 20.0, 1.0])
    u_correct = project(front["lidar2img_final"], X_lidar)
    K_native = np.array([
        [1266.4172, 0.0, 800.0],
        [0.0, 1266.4172, 450.0],
        [0.0, 0.0, 1.0],
    ])
    u_native = project(build_lidar2img(K_native, L_std), X_lidar)
    assert abs(u_native[0] - u_correct[0]) > 600.0, (u_native, u_correct)

    print("OK: SparseDriveV2 fixed-rig preprocessing (CPU only).")
    print(f"  B2D lidar2ego == CARLA pose @ C (max diff {diff:.1e})")
    print("  fixed lidar2ego @ C: rotation ~C, t=(-0.4499, 0.0000, 1.8068)")
    print("  raw fixed lidar2ego is near identity -> 90 deg wrong for the agent")
    print("  K: 1600x900 -> x0.44 704x396 -> crop 12 -> 704x384 (cx=352, cy=186)")
    print(f"  CAM_FRONT fx*0.44: fixed {ratios['CAM_FRONT']*502.708:.2f} vs B2D 502.71 (+{(ratios['CAM_FRONT']-1)*100:.1f}%)")
    print(f"  CAM_BACK  fx*0.44: fixed {ratios['CAM_BACK']*246.473:.2f} vs B2D 246.47 (+{(ratios['CAM_BACK']-1)*100:.1f}%)")
    print(f"  correct front projection (10L,20F): u={u_ok[0]:.1f}; skip-C u={u_bad[0]:.1f}")
    print(f"  native-K-after-scale: u={u_native[0]:.1f} vs correct {u_correct[0]:.1f}")
    print("  => patch native K/lidar2cam/lidar2ego BEFORE the 0.44 scale; don't use native lidar2img")


if __name__ == "__main__":
    main()
