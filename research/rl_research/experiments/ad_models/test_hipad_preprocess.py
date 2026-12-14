#!/usr/bin/env python3
"""CPU-only check of HiP-AD fixed-rig preprocessing / 4x4 lidar2img contract.

HiP-AD consumes `LIDAR2IMG = CAM2IMG @ LIDAR2CAM` (standard, no `.T`) and
`LIDAR2CAM` directly; final image is 640x352 (pipeline 0.4 + crop 8). This is
different from SparseDriveV2/AlignDrive, which store `lidar2cam.T` and rebuild
inside the agent.

Also verifies that the existing 6V bundle (K 3x3 + lidar2img 3x4) can recover
`lidar2cam` via `inv(K4) @ [P3; 0,0,0,1]`, so no new camera field is strictly
required for HiP-AD.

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

from hipad_fixed_rig_preprocess import (  # noqa: E402
    AUG_SCALE,
    CROP_H,
    FINAL_DIM,
    build_lidar2img4,
    prepare_package,
    recover_lidar2cam,
)
from sparsedrivev2_fixed_rig_preprocess import (  # noqa: E402
    B2D_LIDAR_FROM_CARLA,
    build_lidar2img,
)

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
REPO = ROOT / "rl_research/repos/ad_models/hipad"
CAL = HERE / "sparsedrivev2_fixed_rig_calib.json"


def load_hipad_constants(path: Path) -> dict:
    """Execute only the LIDAR2IMG/LIDAR2CAM/CAM2IMG/LIDAR2EGO assignments."""
    tree = ast.parse(path.read_text())
    wanted = {"LIDAR2IMG", "LIDAR2CAM", "CAM2IMG", "LIDAR2EGO"}
    ns: dict = {"np": np}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(t, ast.Name) and t.id in wanted for t in node.targets):
            exec(compile(ast.Module([node], []), str(path), "exec"), ns)
    missing = wanted - set(ns)
    assert not missing, missing
    return ns


def project(P: np.ndarray, X: np.ndarray) -> np.ndarray:
    q = P @ X
    return q[:2] / q[2]


def main() -> None:
    pkg = json.loads(CAL.read_text())
    prepared = prepare_package(pkg)
    const = load_hipad_constants(REPO / "b2d_agent.py")
    C = B2D_LIDAR_FROM_CARLA

    # --- HiP-AD contract: P = K4 @ L (standard, no transpose) ------------
    max_contract = 0.0
    for cam in prepared["camera_order"]:
        P = const["LIDAR2IMG"][cam]
        K = const["CAM2IMG"][cam]
        L = const["LIDAR2CAM"][cam]
        max_contract = max(max_contract, np.abs(P - K @ L).max())
        assert np.abs(P - K @ L).max() < 2e-5
        # The transposed variant is a different contract.
        assert np.abs(P - K @ L.T).max() > 1.0
    assert max_contract < 2e-5

    # --- B2D lidar2ego == CARLA pose @ C --------------------------------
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
    assert np.abs(const["LIDAR2EGO"] - b2d_lidar2ego).max() < 1e-9
    assert np.allclose(prepared["lidar2ego"][:3, :3], C[:3, :3], atol=0.03)

    # --- 640x352 / K scale + crop ---------------------------------------
    H = 900.0
    W = 1600.0
    fH, fW = FINAL_DIM
    resize = max(fH / H, fW / W)
    resize_dims = (int(W * resize), int(H * resize))
    crop_h = resize_dims[1] - fH
    assert abs(resize - AUG_SCALE) < 1e-12
    assert resize_dims == (640, 360)
    assert crop_h == CROP_H == 8

    for name in prepared["camera_order"]:
        cam = prepared["cameras"][name]
        K = cam["cam_intrinsic_native"]
        Kr = cam["cam_intrinsic_resized"]
        Kf = cam["cam_intrinsic_final"]
        assert np.allclose(Kr[:2, :], K[:2, :] * AUG_SCALE)
        assert np.allclose(Kr[:2, 2], [320.0, 180.0])
        assert np.allclose(Kf[1, 2], 172.0)
        assert np.allclose(cam["lidar2img_final"][3], [0.0, 0.0, 0.0, 1.0])

        # Existing bundle: K + 3x4 P (CARLA frame) -> recover standard lidar2cam.
        L_carla = np.asarray(pkg["cameras"][name]["lidar2cam"], dtype=np.float64)
        P3_carla = np.asarray(pkg["cameras"][name]["lidar2img"], dtype=np.float64)
        L_rec = recover_lidar2cam(K, P3_carla)
        assert np.abs(L_rec - L_carla).max() < 1e-9
        L_b2d_rec = L_rec @ C
        assert np.abs(L_b2d_rec - cam["lidar2cam_standard"]).max() < 1e-9
        assert np.abs(
            build_lidar2img4(Kf, L_b2d_rec) - cam["lidar2img_final"]
        ).max() < 1e-9

    # --- fx differences vs HiP-AD hardcoded K ---------------------------
    hipad_fx = {"CAM_BACK": 560.166031}
    ratios = {}
    for name in prepared["camera_order"]:
        fx_fixed = prepared["cameras"][name]["cam_intrinsic_final"][0, 0]
        fx_hipad = hipad_fx.get(name, 1142.51841) * AUG_SCALE
        ratios[name] = fx_fixed / fx_hipad
    assert ratios["CAM_FRONT"] > 1.10
    assert ratios["CAM_BACK"] > 1.44

    # --- projection: B2D lidar frame needs @ C --------------------------
    front = prepared["cameras"]["CAM_FRONT"]
    L_b2d = front["lidar2cam_standard"]
    X_lidar = np.linalg.inv(L_b2d) @ np.array([5.0, 0.0, 20.0, 1.0])
    u_ok = project(front["lidar2img_final"], X_lidar)

    L_carla = np.asarray(pkg["cameras"]["CAM_FRONT"]["lidar2cam"], dtype=np.float64)
    P_wrong = build_lidar2img(front["cam_intrinsic_final"], L_carla)
    u_bad = project(P_wrong, X_lidar)
    assert abs(u_bad[0] - u_ok[0]) > 1000.0

    print("OK: HiP-AD fixed-rig preprocessing (CPU only).")
    print(f"  LIDAR2IMG == CAM2IMG @ LIDAR2CAM (standard, no .T; max diff {max_contract:.1e})")
    print("  LIDAR2EGO == CARLA pose @ C (diff 0)")
    print("  final 640x352: K native -> x0.4 (cx=320, cy=180) -> crop cy=172")
    print("  current 3x4 bundle -> recover lidar2cam: max diff < 1e-9")
    fx_front = front["cam_intrinsic_final"][0, 0]
    fx_back = prepared["cameras"]["CAM_BACK"]["cam_intrinsic_final"][0, 0]
    print(f"  CAM_FRONT fx*0.4: fixed {fx_front:.2f} vs HiP-AD 457.01 (+{(ratios['CAM_FRONT']-1)*100:.1f}%)")
    print(f"  CAM_BACK  fx*0.4: fixed {fx_back:.2f} vs HiP-AD 224.07 (+{(ratios['CAM_BACK']-1)*100:.1f}%)")
    print(f"  front projection (5R,20F): correct u={u_ok[0]:.1f}; skip-C u={u_bad[0]:.1f}")
    print("  => HiP-AD needs 4x4 lidar2img + standard lidar2cam, 640x352; bundle is sufficient")


if __name__ == "__main__":
    main()
