#!/usr/bin/env python3
"""CPU-only B2D HD-map NPZ format check.

HTTP range reads show each sampled map NPZ has a single `arr.npy` entry.
Local B2D loaders (DriveTransformer, Orion-Lite) and Bench2Drive-Plan read
`data['arr']` with allow_pickle=True. This is a zip/entry-level compatibility
check only; full object dtype/shape/geometry is not verified.

No full map, weights, CARLA, or GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
META = ROOT / "experiments/ad_models/b2d_map_npz_format.json"


def main() -> None:
    d = json.loads(META.read_text())
    s = d["samples"]

    base01 = s["rethinklab/Bench2Drive-Map/Town01_HD_map.npz"]
    new01 = s["rethinklab/Bench2Drive-Map-V0.0.4/Town01_HD_map.npz"]
    assert base01["zip_entry"] == new01["zip_entry"] == "arr.npy"
    assert base01["compressed_bytes"] == 7613505
    assert base01["uncompressed_bytes"] == 42543113
    assert new01["compressed_bytes"] == 5124174
    assert new01["uncompressed_bytes"] == 27842516

    for key in (
        "rethinklab/Bench2Drive-Map/Town13_HD_map.npz",
        "rethinklab/Bench2Drive-Map-V0.0.4/Town13_HD_map.npz",
    ):
        assert s[key]["zip_entry"] == "arr.npy"
        assert s[key]["zip64"] is True

    dt_loader = (
        ROOT
        / "repos/ad_models/drivetransformer/adzoo/drivetransformer/mmdet3d_plugin/datasets/preprocess_bench2drive_drivetransformer.py"
    ).read_text()
    orion_loader = (ROOT / "repos/ad_models/orion_lite/mmcv/datasets/prepare_B2D.py").read_text()
    for text in (dt_loader, orion_loader):
        assert "['arr']" in text
        assert "allow_pickle=True" in text

    assert d["loader_contract"]["require_allow_pickle"] is True
    assert "data['arr']" in d["loader_contract"]["b2d_plan"]
    assert "NOT verified" in d["decision"]
    assert any("ZIP64" in n for n in d["notes"])
    assert any("no full map" in n for n in d["notes"])

    print("OK: B2D HD-map NPZ format (CPU only, range metadata).")
    print("  sampled maps: single arr.npy entry")
    print("  base Town01: 7,613,505 B compressed / 42,543,113 B uncompressed")
    print("  0.0.4 Town01: 5,124,174 B compressed / 27,842,516 B uncompressed")
    print("  Town13 uses ZIP64; np.load support expected, not exercised")
    print("  loaders use data['arr'] + allow_pickle=True; content not fully verified")


if __name__ == "__main__":
    main()
