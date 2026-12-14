#!/usr/bin/env python3
"""CPU-only check of AlignDrive fixed-rig preprocessing.

AlignDrive renders 1600x900 with `resize_scale=1`, then its pipeline resizes by
0.4 to 640x360 and crops 8 px to 640x352. This is different from SparseDriveV2's
0.44 -> 704x384 pipeline; sharing the SparseDriveV2 pre-scale would double-scale
K (0.44 * 0.4 = 0.176).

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

from aligndrive_fixed_rig_preprocess import (  # noqa: E402
    AUG_SCALE,
    CROP_H,
    FINAL_DIM,
    RENDER_SCALE,
    prepare_package,
)
from sparsedrivev2_fixed_rig_preprocess import (  # noqa: E402
    B2D_LIDAR_FROM_CARLA,
    build_lidar2img,
    scale_intrinsic,
)

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
REPO = ROOT / "rl_research/repos/ad_models/aligndrive"
CAL = HERE / "sparsedrivev2_fixed_rig_calib.json"


def project(P: np.ndarray, X: np.ndarray) -> np.ndarray:
    q = P @ X
    return q[:2] / q[2]


def main() -> None:
    pkg = json.loads(CAL.read_text())
    prepared = prepare_package(pkg)
    C = B2D_LIDAR_FROM_CARLA

    # --- source constants -------------------------------------------------
    agent_src = (REPO / "b2d_agent.py").read_text()
    cfg_src = (REPO / "bench2drive_config.py").read_text()
    assert "resize_scale = 1" in agent_src
    assert "'final_dim': (352, 640)" in cfg_src
    assert "'resize_lim': (0.4, 0.47)" in cfg_src
    assert "'bot_pct_lim': (0.0, 0.0)" in cfg_src
    assert "'use_lidar': False" in cfg_src
    assert RENDER_SCALE == 1.0 and AUG_SCALE == 0.4
    assert FINAL_DIM == (352, 640) and CROP_H == 8

    # --- get_augmentation math -------------------------------------------
    H = 900 * RENDER_SCALE
    W = 1600 * RENDER_SCALE
    fH, fW = FINAL_DIM
    resize = max(fH / H, fW / W)
    resize_dims = (int(W * resize), int(H * resize))
    newW, newH = resize_dims
    crop_h = int(newH - fH)
    assert abs(resize - 0.4) < 1e-12
    assert resize_dims == (640, 360)
    assert crop_h == CROP_H == 8

    # --- K / crop ---------------------------------------------------------
    for name in prepared["camera_order"]:
        cam = prepared["cameras"][name]
        K = cam["cam_intrinsic_native"]
        Kr = cam["cam_intrinsic_resized"]
        Kf = cam["cam_intrinsic_final"]
        assert np.allclose(Kr[:2, :], K[:2, :] * 0.4)
        assert np.allclose(Kr[:2, 2], [320.0, 180.0])
        assert np.allclose(Kf[1, 2], 172.0)
        assert np.allclose(
            cam["lidar2img_final"],
            build_lidar2img(Kf, cam["lidar2cam_standard"]),
        )
        assert np.allclose(cam["lidar2cam_agent"], cam["lidar2cam_standard"].T)

    # --- B2D LiDAR convention: same C / .T as SparseDriveV2 --------------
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
    assert np.abs(carla_lidar2ego @ C - b2d_lidar2ego).max() < 1e-9
    assert np.allclose(prepared["lidar2ego"][:3, :3], C[:3, :3], atol=0.03)

    # --- fixed K vs AlignDrive hardcoded K -------------------------------
    align_fx = {"CAM_BACK": 560.16603057}
    ratios = {}
    for name in prepared["camera_order"]:
        fx_fixed = prepared["cameras"][name]["cam_intrinsic_final"][0, 0]
        fx_align = align_fx.get(name, 1142.51841) * AUG_SCALE
        ratios[name] = fx_fixed / fx_align
    assert ratios["CAM_FRONT"] > 1.10
    assert ratios["CAM_BACK"] > 1.44

    # --- projection: correct vs AlignDrive K vs double-scale -------------
    front = prepared["cameras"]["CAM_FRONT"]
    L_std = front["lidar2cam_standard"]
    X_lidar = np.linalg.inv(L_std) @ np.array([5.0, 0.0, 20.0, 1.0])
    u_correct = project(front["lidar2img_final"], X_lidar)

    K_align = np.array([
        [1142.51841 * 0.4, 0.0, 320.0],
        [0.0, 1142.51841 * 0.4, 172.0],
        [0.0, 0.0, 1.0],
    ])
    u_align = project(build_lidar2img(K_align, L_std), X_lidar)

    K_double = scale_intrinsic(front["cam_intrinsic_native"], 0.44)
    K_double[:2, :] *= 0.4
    K_double[1, 2] -= CROP_H
    u_double = project(build_lidar2img(K_double, L_std), X_lidar)

    assert abs(u_correct[0] - u_double[0]) > 200.0
    assert (704, 384) != FINAL_DIM

    print("OK: AlignDrive fixed-rig preprocessing (CPU only).")
    print("  resize_scale=1 -> render 1600x900; pipeline x0.4 -> 640x360 -> crop 8 -> 640x352")
    print("  K: native -> x0.4 (cx=320, cy=180) -> crop cy=172")
    fx_front = prepared["cameras"]["CAM_FRONT"]["cam_intrinsic_final"][0, 0]
    fx_back = prepared["cameras"]["CAM_BACK"]["cam_intrinsic_final"][0, 0]
    print(f"  CAM_FRONT fx*0.4: fixed {fx_front:.2f} vs AlignDrive 457.01 (+{(ratios['CAM_FRONT']-1)*100:.1f}%)")
    print(f"  CAM_BACK  fx*0.4: fixed {fx_back:.2f} vs AlignDrive 224.07 (+{(ratios['CAM_BACK']-1)*100:.1f}%)")
    print(f"  correct front u(5R,20F)={u_correct[0]:.1f}; AlignDrive-K u={u_align[0]:.1f}; double-scale u={u_double[0]:.1f}")
    print("  SparseDriveV2 final 704x384 != AlignDrive 640x352 (model-specific dispatch needed)")
    print("  lidar2ego/lidar2cam: same B2D C + .T convention")
    print("  => do not reuse SparseDriveV2 0.44/704x384 preprocessing for AlignDrive")


if __name__ == "__main__":
    main()
