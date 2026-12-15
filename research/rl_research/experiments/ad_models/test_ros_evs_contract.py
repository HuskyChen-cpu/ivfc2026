#!/usr/bin/env python3
"""CPU-only ROS-EVS paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ros_evs")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "ROS-EVS" and d["arxiv"] == "2612.20007"
    assert "v1" in d["version"] and "2026-12-12" in d["version"]
    assert "9 pages" in d["version"] and "3 figures" in d["version"] and "3 tables" in d["version"]
    assert "cs.CV" in d["version"] and "no venue" in d["venue"].lower()
    assert d["authors"] == ["Miaoxin Shen", "Yunong Mao", "Lei He"]
    assert any("Tsinghua University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO public ROS-EVS repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no ROS-EVS code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()
    assert "34.5183" in abstract and "34.1150" in abstract and "28.51/26.28/24.55" in abstract
    assert "Co-Seed" in abstract and "RDC" in abstract and "SurfGuide" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "2612.20007v1" in source and "paper-only" in source
    assert "does not change" in source

    mr = d["metrics_results"]
    w = mr["Waymo_TableI"]
    assert "34.5183/28.0114/28.9090" in w and "32.7654/24.2569/27.5752" in w and "OmniRe34.3697" in w
    c = mr["CARLA_TableII"]
    assert "34.1150" in c and "24.5955/26.3346/28.6083/28.4156/26.2182/24.5025" in c
    assert "28.51/26.28/24.55" in c and "+0.76/+0.37/+0.10" in c and "34.12" in c
    ab = mr["Ablation_TableIII"]
    assert "33.9039" in ab and "34.1394" in ab and "34.1463" in ab and "34.1150" in ab
    assert "+0.44–0.51dB" in ab and "+0.70–0.95dB" in ab and "1.12–1.36dB" in ab
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["extrapolative_view_synthesis"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 9 and audit["paper_tables"] == 3 and audit["paper_figures"] == 3

    print("OK: ROS-EVS paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.20007v1 (2026-12-12, 9 pages/3 figures/3 tables, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; Tsinghua/UCAS/Inner Mongolia Univ)")
    print("  paper-only: no ROS-EVS repo/code/weights/data (GitHub title search 0); no local execution; no CARLA/Waymo/GPU/weights/data")
    print("  method 3DGS EVS: Co-Seed visual+LiDAR Gaussian seeding; RDC LiDAR-residual/multi-view depth calibration; SurfGuide boundary-preserving visibility-consistent off-trajectory RGB-D supervision")
    print("  results Waymo observed 34.5183dB (+0.15 OmniRe)/temporal32.7654; CARLA five-scene lateral1–3m direction-avg28.51/26.28/24.55dB best all six settings; ablation SurfGuide +0.70–0.95dB")
    print("  caveats Waymo off-trajectory qualitative/no GT, CARLA 5 scenes/version unstated, newly disoccluded regions under-constrained; offline rendering not planner/S7 fixed-rig6V/S5; rendering watchlist; 未实测")


if __name__ == "__main__":
    main()
