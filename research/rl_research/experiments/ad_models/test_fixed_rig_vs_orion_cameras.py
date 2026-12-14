#!/usr/bin/env python3
"""CPU-only fixed-rig-v1 vs ORION/MindDrive camera contract check.

Reads the official fixed-rig JSON (read-only), extracts the 6 camera specs, and
compares them with the hard-coded ORION/MindDrive agent sensor table. No CARLA,
no GPU, no model, no SDK modification.

Usage:
  python3 test_fixed_rig_vs_orion_cameras.py \
      --rig /home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

# ORION / MindDrive team_code sensor table (same for both agents).
# Source: PCLA/pcla_agents/{orion,minddrive}/..._agent.py sensors()
ORION_CAMERAS = {
    "CAM_FRONT":       dict(x=0.80, y=0.00, z=1.60, yaw=0.0,   fov=70.0),
    "CAM_FRONT_LEFT":  dict(x=0.27, y=-0.55, z=1.60, yaw=-55.0, fov=70.0),
    "CAM_FRONT_RIGHT": dict(x=0.27, y=0.55, z=1.60, yaw=55.0,  fov=70.0),
    "CAM_BACK":        dict(x=-2.00, y=0.00, z=1.60, yaw=180.0, fov=110.0),
    "CAM_BACK_LEFT":   dict(x=-0.32, y=-0.55, z=1.60, yaw=-110.0, fov=70.0),
    "CAM_BACK_RIGHT":  dict(x=-0.32, y=0.55, z=1.60, yaw=110.0, fov=70.0),
}

ORDER = [
    "CAM_FRONT",
    "CAM_FRONT_LEFT",
    "CAM_FRONT_RIGHT",
    "CAM_BACK",
    "CAM_BACK_LEFT",
    "CAM_BACK_RIGHT",
]


def fov_from_k(k: list[list[float]], width: int) -> float:
    fx = float(k[0][0])
    return math.degrees(2.0 * math.atan(width / (2.0 * fx)))


def load_rig(path: Path) -> dict:
    d = json.loads(path.read_text())
    if d.get("profile", "").find("fixed") < 0 and "sensors" not in d:
        raise ValueError("not a fixed-rig JSON: %s" % path)
    return d


def wrap180(deg: float) -> float:
    return (deg + 180.0) % 360.0 - 180.0


def compare(rig: dict) -> list[dict]:
    out = []
    for name in ORDER:
        cam = rig["sensors"][name]
        K = cam["camera"]["fov_only"]["effective_k"]
        width, height = cam["camera"]["output_image_size"]
        fov_calc = fov_from_k(K, width)
        fov_meta = float(cam["camera"]["fov_only"]["attributes"]["fov"])
        loc = cam["actor_location_m"]
        rot = cam["carla_rotation_deg"]
        ref = ORION_CAMERAS[name]
        out.append({
            "name": name,
            "fx": float(K[0][0]), "fy": float(K[1][1]),
            "cx": float(K[0][2]), "cy": float(K[1][2]),
            "width": int(width), "height": int(height),
            "fov_meta": fov_meta, "fov_from_k": fov_calc,
            "x": float(loc[0]), "y": float(loc[1]), "z": float(loc[2]),
            "yaw": float(rot["yaw"]),
            "orion_x": ref["x"], "orion_y": ref["y"], "orion_z": ref["z"],
            "orion_yaw": ref["yaw"], "orion_fov": ref["fov"],
            "dx": float(loc[0]) - ref["x"],
            "dy": float(loc[1]) - ref["y"],
            "dz": float(loc[2]) - ref["z"],
            "dyaw": wrap180(float(rot["yaw"]) - ref["yaw"]),
            "dyaw_raw": float(rot["yaw"]) - ref["yaw"],
            "dfov": fov_calc - ref["fov"],
        })
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--rig",
        default="/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json",
    )
    args = ap.parse_args()
    rig = load_rig(Path(args.rig))
    rows = compare(rig)

    print("fixed-rig-v1 vs ORION/MindDrive camera table")
    print("name              fx      fov  x      y      z     yaw    | d(x,y,z) m          d(yaw) d(fov)")
    for r in rows:
        print(
            f"{r['name']:<17} {r['fx']:7.1f} {r['fov_from_k']:5.1f} "
            f"{r['x']:6.3f} {r['y']:6.3f} {r['z']:5.3f} {r['yaw']:7.2f} | "
            f"({r['dx']:+.3f},{r['dy']:+.3f},{r['dz']:+.3f}) "
            f"{r['dyaw']:+7.2f} {r['dfov']:+6.2f}"
        )

    # Hard contract checks.
    assert len(rows) == 6
    for r in rows:
        assert r["width"] == 1600 and r["height"] == 900, r["name"]
        assert abs(r["fov_meta"] - r["fov_from_k"]) < 0.1, (r["name"], r["fov_meta"], r["fov_from_k"])
        assert 60.0 < r["fov_from_k"] < 95.0, (r["name"], r["fov_from_k"])
    print("\nOK: 6 cameras, 1600x900, K/fov consistent.")

    # Report deltas that matter for ORION/MindDrive adaptation.
    print("\nLarge deltas (|dx|>0.1 or |dy|>0.1 or |dz|>0.1 or |dyaw|>1 or |dfov|>1):")
    for r in rows:
        if (abs(r["dx"]) > 0.1 or abs(r["dy"]) > 0.1 or abs(r["dz"]) > 0.1
                or abs(r["dyaw"]) > 1.0 or abs(r["dfov"]) > 1.0):
            print(f"  {r['name']}: d=({r['dx']:+.3f},{r['dy']:+.3f},{r['dz']:+.3f}) "
                  f"dyaw={r['dyaw']:+.2f} dfov={r['dfov']:+.2f}")


if __name__ == "__main__":
    main()
