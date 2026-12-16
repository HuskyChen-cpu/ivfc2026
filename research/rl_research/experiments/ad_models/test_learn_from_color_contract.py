#!/usr/bin/env python3
"""CPU-only Learn from Color, Deploy without it code-level/metadata contract check."""
from __future__ import annotations
import ast
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/learn_from_color")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Learn from Color, Deploy without it" and d["arxiv"] == "2612.14063"
    assert "v1" in d["version"] and "2026-12-08" in d["version"] and "8 pages" in d["version"]
    assert "cs.CV" in d["version"] and "CC BY 4.0" in d["version"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Shenbagaraj Kannapiran" and d["authors"][-1] == "Camillo Jose Taylor"
    assert any("Pennsylvania" in a for a in d["affiliations"]) and any("Burro" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "NO root LICENSE" in d["license"]["repo"] and "DINOv3" in d["license"]["repo"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["commit"] == "0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3"
    assert "NO root LICENSE" in audit["repo_license"]
    assert "2612.14063v1" in source and "0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "43.04" in mr["SemanticKITTI_TableI"] and "66.54" in mr["SemanticKITTI_TableI"]
    assert "69.44" in mr["indoor_TableII"] and "32.76" in mr["indoor_TableII"]
    assert "71.30" in mr["cross_sensor_TableIII"] and "55.13" in mr["cross_sensor_TableIII"] and "59.09" in mr["cross_sensor_TableIII"]
    assert "58.80" in mr["cross_sensor_TableIII"] and "66.27" in mr["cross_sensor_TableIII"]
    assert "73.76" in mr["beam_reduction_TableIV"] and "44.71" in mr["beam_reduction_TableIV"] and "1.49" in mr["beam_reduction_TableIV"]

    # CPU code-level checks: 8 Python files AST + numpy-only geometry.py contract
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 8, len(py_files)
    for p in py_files:
        ast.parse(p.read_text(), filename=str(p))
    assert not (CODE / "LICENSE").exists()
    assert "DINOv3 License" in (CODE / "assets/DINOv3-LICENSE.md").read_text()
    readme = (CODE / "README.md").read_text()
    assert "https://huggingface.co/shenbax/learn-from-color" in readme
    assert "shenbax/learn-from-color" in readme and "Training code is planned" in readme
    req = (CODE / "requirements.txt").read_text()
    assert "torch==2.10.0" in req and "transformers==4.57.6" in req and "ouster-sdk==1.0.1" in req
    docker = (CODE / "Dockerfile").read_text()
    assert "ros:jazzy-ros-base" in docker and "cu128" in docker
    predictor = (CODE / "learn_from_color/predictor.py").read_text()
    assert 'MODEL_ID = "shenbax/learn-from-color"' in predictor and 'MODEL_REVISION = "v1.0"' in predictor
    assert "torch.cuda.is_available()" in predictor and "is_bf16_supported()" in predictor

    gp = CODE / "learn_from_color/geometry.py"
    spec = importlib.util.spec_from_file_location("lfc_geometry_contract", gp)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lfc_geometry_contract"] = mod
    spec.loader.exec_module(mod)

    az = mod.fixed_azimuths()
    assert az.shape == (1024,) and az.dtype == np.float32 and np.isfinite(az).all()
    assert az[0] > -np.pi and az[-1] < np.pi

    w = mod.nearest_returns(np.array([0, 0, 1]), np.array([5.0, 2.0, 3.0]), np.array([10, 11, 12]), 4)
    assert w.tolist() == [11, 12, -1, -1]
    assert mod.nearest_returns(np.array([], dtype=np.int64), np.array([], dtype=np.float32), np.array([], dtype=np.int64), 3).tolist() == [-1, -1, -1]

    # align_native_columns: H=2 native rows x W=4 azimuths -> H x 1024 x 3
    ranges = np.array([[10.0, 20.0, 0.0, 5.0], [30.0, 40.0, 50.0, 60.0]], dtype=np.float32)
    intensity = np.array([[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0]], dtype=np.float32)
    validity = np.array([[1, 1, 0, 1], [1, 1, 1, 1]], dtype=np.float32)
    elevations = np.array([-0.1, 0.1], dtype=np.float64)
    azimuths = np.linspace(-np.pi, np.pi, 4, endpoint=False, dtype=np.float32)
    x, ids = mod.align_native_columns(ranges, intensity, validity, elevations, azimuths)
    assert x.shape == (2, 1024, 3) and ids.shape == (2, 1024)
    assert x[..., 2].sum() == 7.0  # one invalid return filtered
    for row, col in ((0, 0), (0, 1), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3)):
        r = int(np.floor(((azimuths[col] + np.pi) % (2 * np.pi)) * (1024 / (2 * np.pi))))
        assert x[row, r, 2] == 1.0
        assert np.isclose(x[row, r, 0], ranges[row, col])
        assert np.isclose(x[row, r, 1], intensity[row, col])

    # duplicate cell -> nearest range wins
    r2 = np.array([[9.0, 4.0]], dtype=np.float32)
    i2 = np.array([[1.0, 2.0]], dtype=np.float32)
    v2 = np.array([[1.0, 1.0]], dtype=np.float32)
    phi2 = np.array([0.0, 0.0], dtype=np.float32)
    x2, ids2 = mod.align_native_columns(r2, i2, v2, np.array([0.0]), phi2)
    r0 = 512  # phi=0 -> ((0+pi) mod 2pi) * 1024/(2pi)
    assert np.isclose(x2[0, r0, 0], 4.0) and np.isclose(x2[0, r0, 1], 2.0)

    for bad in (
        lambda: mod.align_native_columns(ranges, intensity[:, :3], validity, elevations, azimuths),
        lambda: mod.align_native_columns(ranges, intensity, validity, np.array([0.1, 0.1]), azimuths),
        lambda: mod.align_native_columns(ranges, intensity, validity, elevations, np.full((2, 4), np.nan)),
    ):
        try:
            bad()
            raise AssertionError("expected ValueError")
        except ValueError:
            pass

    class F:
        w = 4
        status = np.array([1, 1, 0, 1], dtype=np.int64)
        measurement_id = np.arange(4, dtype=np.int64)

        def __init__(self, tilt=False):
            self.tilt = tilt

        def field(self, name):
            suffix = name[-1]
            if name.startswith("RANGE"):
                return np.array([[1000 * (1 + c + (0 if suffix != "2" else 1)) for c in range(4)]] * 2, dtype=np.int64)
            return np.array([[c + 1 for c in range(4)]] * 2, dtype=np.int64)

    class Info:
        beam_altitude_angles = [0.0, 5.0]
        beam_azimuth_angles = [0.0, 0.0]

        def __init__(self, tilt=False):
            rot = np.eye(3)
            if tilt:
                rot = np.array([[1.0, 0.0, 0.1], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
            self.lidar_to_sensor_transform = np.vstack([np.hstack([rot, np.zeros((3, 1))]), [0, 0, 0, 1]])

    out = mod.ouster_native_frame(F(), Info(), return_index=1)
    assert out["measurements"].shape == (2, 1024, 3) and out["elevations"].shape == (2,)
    assert out["azimuths"].shape == (1024,) and out["native_point_indices"].shape == (2, 1024)
    try:
        mod.ouster_native_frame(F(), Info(tilt=True))
        raise AssertionError("expected tilted transform ValueError")
    except ValueError:
        pass
    try:
        mod.ouster_native_frame(F(), Info(), return_index=3)
        raise AssertionError("expected return_index ValueError")
    except ValueError:
        pass

    assert not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.npz"))
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    print("OK: Learn from Color, Deploy without it code-level/metadata/license contract check (CPU only).")
    print("  arXiv 2612.14063v1 (2026-12-08, 8 pages/4 figures/4 tables, cs.CV/cs.RO; CC BY 4.0; no venue; GRASP Lab UPenn/Burro)")
    print("  repo k-shenbagaraj/learn-from-color commit 0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3 (2026-12-10); inference-only; NO root LICENSE (DINOv3 License in assets); HF weights shenbax/learn-from-color v1.0 + dataset not downloaded")
    print("  CPU checks: 8 Python AST-pass; numpy geometry.py contract tests pass (1024-col azimuth, nearest-return tie/range, canonical elevation binning/invalid filtering/duplicate nearest, shape/elevation/azimuth ValueErrors, ouster_native_frame yaw-only + tilted rejection); requirements/Dockerfile CUDA12.8-ROS Jazzy-BF16/CUDA checks read")
    print("  paper results: SemanticKITTI pseudo-label 43.04→KITTI fine-tune 66.54 mIoU; frozen 5-class PandaSet71.30/GOOSE55.13/SemKITTI66.27/nuScenes58.80/POSS59.09/RELLIS48.37 OS1-64,42.03 VLP-32C; indoor teacher agreement69.44 vs SAM3 32.76; Huge+ 73.76@128 beams,44.71@32,41.24@16 vs SAM3 1.49/0.50; RTX5090 Huge+44.8ms vs SAM3 108–135ms")
    print("  caveats: inference-only no training code/no root license/DINOv3 terms/HF weights+dataset not downloaded/CUDA12.8 BF16 GPU Docker+ROS2; perception-only LiDAR segmentation not planner/CARLA/S7 fixed-rig6V/S5 work-zone; LiDAR perception watchlist; 未实测")


if __name__ == "__main__":
    main()
