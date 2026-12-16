#!/usr/bin/env python3
"""CPU-only SRCE paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/srce")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "SRCE" and d["arxiv"] == "2612.14576"
    assert "v1" in d["version"] and "2026-12-09" in d["version"] and "36 pages" in d["version"]
    assert "cs.CV" in d["version"] and "Measurement" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO public repo/code/weights/data" in d["license"]["repo"]
    assert d["authors"] == ["Xin Zhao", "Kun Jiang", "Mengmeng Yang", "Diange Yang"]
    assert any("Tsinghua" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no public SRCE repo/code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()

    mr = d["metrics_results"]
    t2 = mr["nuScenes_Table2"]
    assert "841/0.2559" in t2 and "475/0.5184" in t2 and "8.0683%" in t2
    assert "816/0.2748" in t2 and "428/0.5652" in t2 and "7.6607%" in t2
    assert "2.8852" in t2 and "2.4146" in t2 and "3.06%" in t2 and "10.98%" in t2 and "0.4076" in t2
    assert "37.9301" in mr["class_AP_caveats"] and "28.5320" in mr["class_AP_caveats"]
    assert "466" in mr["parameter_control_Table5"] and "475" in mr["parameter_control_Table5"]
    assert "36.9411" in mr["parameter_control_Table5"] and "40.0240" in mr["parameter_control_Table5"]
    assert "10.5408" in mr["cross_dataset_Table7"] and "6.8393" in mr["cross_dataset_Table7"]
    assert "0.3910" in mr["cross_dataset_Table7"] and "0.6721" in mr["cross_dataset_Table7"]
    assert "9,088" in mr["cost"]
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.14576v1" in source and "paper-only" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["sparse_lidar_detection"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 36 and audit["paper_tables"] == 12 and audit["paper_figures"] == 7

    print("OK: SRCE paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.14576v1 (2026-12-09, 36 pages/12 tables/7 figures, cs.CV; arXiv nonexclusive-distrib 1.0; preprint under review at Measurement; Tsinghua)")
    print("  paper-only: no public SRCE repo/code/weights/data (GitHub title search 0; no code URL); no nuScenes/Waymo/STF/GPU/CARLA")
    print("  method sensor-origin + nearby-surface relative context (local support/inward-outward/relative height, nine descriptors; 9->64->128 shared encoder 9,088 params; conditional residual fusion before sparse diffusion in FSHNet; no extra sensor/temporal input)")
    print("  results nuScenes 4,913 holdout 40-50m 1-5 returns matched 5-epoch batch8 seed666: car TP841/FP0.2559 vs FSHNet816/0.2748 (+3.06%), ped475/0.5184 vs428/0.5652 (+10.98%), mean ten-class sparse AP8.0683 vs7.6607 (+0.4076pp), total FP/frame2.8852 vs2.4146; ped AP37.9301->40.0240, car AP28.6412->28.5320; control ped466/0.5677/36.9411->475/0.5184/40.0240; Waymo/STF mixed")
    print("  caveats single-sweep single-seed custom sparse AP not official mAP/NDS; car AP lower/total FP higher/STF weather tiny; no code/weights/data; perception-only LiDAR detection watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测")


if __name__ == "__main__":
    main()
