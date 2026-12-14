#!/usr/bin/env python3
"""CPU-only check of the S7 camera x-sign convention (front camera).

Resolves the long-standing "left/right sign" caveat: B2D uses ego y=left,
CARLA/fixed-rig uses y=right. After converting the y sign, a physical right
point lands on the right side of both images; no image flip is needed.

No CARLA, no GPU, no weights, no images.
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from s7_camera_sign_geometry import check_all_cameras, check_front  # noqa: E402

CAL = HERE / "sparsedrivev2_fixed_rig_calib.json"
HIPAD_AGENT = Path(
    "/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/hipad/b2d_agent.py"
)


def load_hipad_constants() -> dict:
    tree = ast.parse(HIPAD_AGENT.read_text())
    wanted = {"LIDAR2IMG", "LIDAR2CAM", "CAM2IMG", "LIDAR2EGO"}
    ns: dict = {"np": __import__("numpy")}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(t, ast.Name) and t.id in wanted for t in node.targets):
            exec(compile(ast.Module([node], []), str(HIPAD_AGENT), "exec"), ns)
    missing = wanted - set(ns)
    assert not missing, missing
    return ns


def main() -> None:
    pkg = json.loads(CAL.read_text())
    const = load_hipad_constants()
    all_res = check_all_cameras(pkg, {
        "lidar2ego": const["LIDAR2EGO"],
        "lidar2cam": const["LIDAR2CAM"],
        "lidar2img": const["LIDAR2IMG"],
        "cam2img": const["CAM2IMG"],
    })
    for name, r in all_res.items():
        assert r["b2d_right_u"] > r["b2d_cx"] + 20.0, (name, r)
        assert r["b2d_left_u"] < r["b2d_cx"] - 20.0, (name, r)
        assert r["fixed_right_u"] > r["fixed_cx"] + 20.0, (name, r)
        assert r["fixed_left_u"] < r["fixed_cx"] - 20.0, (name, r)

    r = check_front(pkg)
    center = r["center_u"]

    # Fixed-rig: physical right -> right of image; physical left -> left.
    assert r["fixed_right_u"] > center
    assert r["fixed_left_u"] < center

    # B2D with y-left conversion: same physical sides.
    assert r["b2d_right_u"] > center
    assert r["b2d_left_u"] < center

    # Feeding CARLA y=+2 as "right" into the B2D frame looks left.
    assert r["b2d_wrong_right_u"] < center

    # Both correct projections should be close in side (FOV/pose differ).
    assert abs(r["fixed_right_u"] - r["b2d_right_u"]) < 100
    assert abs(r["fixed_left_u"] - r["b2d_left_u"]) < 100

    print("OK: S7 camera x-sign geometry (CPU only, all 6 cameras).")
    print(f"  center u={center:.1f}")
    print(f"  fixed front: right u={r['fixed_right_u']:.1f}, left u={r['fixed_left_u']:.1f}")
    print(f"  B2D front (y=left): right u={r['b2d_right_u']:.1f}, left u={r['b2d_left_u']:.1f}")
    print(f"  B2D with CARLA y sign (wrong): right u={r['b2d_wrong_right_u']:.1f} -> looks left")
    print("  all 6 cameras (B2D right/left | fixed right/left):")
    for name, x in all_res.items():
        print(f"    {name:16s} {x['b2d_right_u']:7.1f}/{x['b2d_left_u']:7.1f} | "
              f"{x['fixed_right_u']:7.1f}/{x['fixed_left_u']:7.1f}")
    print("  => no image flip; convert ego-y sign for B2D targets/routes/commands")
    print("  => still do a real-image sign smoke before CARLA")


if __name__ == "__main__":
    main()
