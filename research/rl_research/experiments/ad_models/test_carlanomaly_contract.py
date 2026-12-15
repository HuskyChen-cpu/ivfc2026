#!/usr/bin/env python3
"""CPU-only CarlAnomaly paper/site/GitHub static code audit check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/carlanomaly")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    devkit_readme = (REPO / "devkit/README.md").read_text()
    devkit_license = (REPO / "devkit/LICENSE").read_text()
    pyproject = (REPO / "devkit/pyproject.toml").read_text()
    evaluator = (REPO / "devkit/carlanomaly/evaluator.py").read_text()
    download = (REPO / "devkit/carlanomaly/download.py").read_text()
    baselines_license = (REPO / "baselines/LICENSE").read_text()
    baselines_req = (REPO / "baselines/requirements.txt").read_text()
    checkpoints = (REPO / "baselines/download_checkpoints.sh").read_text()
    dev_tree = [x for x in (REPO / "devkit/repo_tree.txt").read_text().splitlines() if x.strip()]
    base_tree = [x for x in (REPO / "baselines/repo_tree.txt").read_text().splitlines() if x.strip()]
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "CarlAnomaly" and d["arxiv"] == "2612.06583"
    assert "v1" in d["version"] and "18 pages" in d["version"] and "cs.CV" in d["version"]
    assert "WACV" in d["venue"] and "2027" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Konstantin Kirchheim"
    assert "Otto von Guericke University Magdeburg" in d["affiliations"][0]
    assert "Graz University of Technology" in d["affiliations"][1]
    assert "nonexclusive" in d["license"]["paper"]
    assert "code MIT" in d["license"]["repo"] and "CC BY 4.0" in d["license"]["repo"]
    assert d["code"]["available"] is True
    assert d["code"]["repo"] == "https://github.com/carlanomaly/devkit"
    assert d["code"]["repo_baselines"] == "https://github.com/carlanomaly/baselines"
    assert d["code"]["commit"] == audit["commit"] == "e028a047fee17556e92c148ce197338f6f28985e"
    assert d["code"]["baselines_commit"] == audit["baselines_commit"] == "bc5ece1701b69da6dcbc38984ee48dc2879cb8a8"
    assert d["code"]["devkit_files"] == 67 and len(dev_tree) == 67
    assert d["code"]["baselines_files"] == 60 and len(base_tree) == 60
    assert d["weights"]["downloaded"] is False and d["weights"]["verified"] is False
    assert audit["repo_verified"] is True and audit["repo_license"] == "MIT (devkit & baselines); data CC BY 4.0"
    assert "e028a047fee17556e92c148ce197338f6f28985e" in commits and "bc5ece1701b69da6dcbc38984ee48dc2879cb8a8" in commits
    assert "MIT License" in devkit_license and "MIT License" in baselines_license
    assert "License: MIT" in devkit_readme and "Data: CC BY 4.0" in devkit_readme
    assert "requires-python = \">=3.10\"" in pyproject and "pytorch-ood" in pyproject
    assert "PixelEvaluator" in evaluator and "SensorEvaluator" in evaluator
    assert "TimestepEvaluator" in evaluator and "ScenarioEvaluator" in evaluator
    assert "def main" in download and "lidar" in download and "base" in download
    assert "carlanomaly" in baselines_req and "spconv-cu124" in baselines_req
    assert "deeplabv3_r50_msp.pt" in checkpoints and "mask4former.pt" in checkpoints
    assert "vjepa2_predictor.pt" in checkpoints and "data.carlanomaly.de" in checkpoints
    assert "728" in abstract and "627" in abstract and "1.3 TB" in abstract
    assert "CC BY 4.0" in source and "no radar" in source.lower()
    assert ("CARLA version not stated" in source or "CARLA version is not stated" in source)
    assert "no S5" in source or "not S5" in source

    m = d["metrics"]["benchmark_table3_AUROC_AP_FPR95"]
    assert m["RGB_DeepLabv3_MaxLogit"]["sample"] == [79.1, 0.2, 91.4]
    assert m["RGB_DeepLabv3_MaxLogit"]["scenario"] == [48.8, 82.3, 91.6]
    assert m["RGB_Mask2Former_RbA"]["sensor"] == [64.4, 17.7, 89.2]
    assert m["LiDAR_Mask4Former_MaxLogit"]["scenario"] == [46.2, 82.2, 92.5]
    assert m["RGB_FramePrediction_MSE"]["sample"] == [73.6, 0.1, 99.9]
    assert m["RGB_V_JEPA2_L2"]["scenario"] == [65.9, 91.3, 88.8]
    assert m["LateFusion_camera_vehicle"]["timestep"] == [69.6, 23.4, 86.6]
    assert m["LateFusion_camera_vehicle"]["scenario"] == [69.0, 91.6, 93.5]
    ds = d["method"]
    assert "101 normal" in ds["dataset"] and "627" in ds["dataset"] and "491,100" in ds["dataset"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["work_zone"] is False
    assert comp["perception_benchmark_only"] is True and comp["code_available"] is True
    assert comp["data_license_clear"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: CarlAnomaly paper/site/GitHub static audit check (CPU only).")
    print("  arXiv 2612.06583v1 (2026-12-03, 18 pages, cs.CV; arXiv nonexclusive-distrib 1.0; accepted WACV 2027; OVGU Magdeburg/TU Graz)")
    print("  Code MIT: devkit commit e028a047... (2026-12-15, 67 files) + baselines bc5ece17... (60 files); data CC BY 4.0 1.3TB not downloaded")
    print("  CARLA 6 towns, 10FPS: 4 RGB cams 1920x1080 + depth/seg + 64ch LiDAR 120m + GNSS/IMU/weather/collision/control; no radar")
    print("  splits: 101 normal 5min train; 627 test 30s (107 normal/520 anomalous); 728 human-verified scenarios/491,100 timesteps; 9 anomaly types/4 tiers")
    print("  devkit: Python>=3.10 torch+pytorch-ood pin; modalities index-aligned; Pixel/Point/Sensor/Timestep/Scenario evaluators AUROC/AUPR/AP/FPR95; partial downloader")
    print("  baselines: Python3.11, spconv/transformers; 6 checkpoints at data.carlanomaly.de; scenario AUROC 46.2-69.0 (V-JEPA2 65.9, late fusion 69.0); 未下载/未跑")
    print("  perception-only CARLA anomaly benchmark; 4-cam+LiDAR rig not S7 fixed-rig 6V+radar; CARLA version unstated; data 1.3TB; no S5 work-zone; watchlist")


if __name__ == "__main__":
    main()
