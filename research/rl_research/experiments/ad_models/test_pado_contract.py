#!/usr/bin/env python3
"""CPU-only PaDO paper/repo-placeholder contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pado")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "PaDO" and d["arxiv"] == "2612.16394"
    assert "v1" in d["version"] and "2026-12-10" in d["version"] and "AAAI 2027 accepted" in d["version"]
    assert "cs.CV" in d["version"]
    assert d["authors"] == ["Hanyoung An", "Sungwoo Park", "Suhyeon Lee", "Hongje Seong"]
    assert any("University of Seoul" in a for a in d["affiliations"])
    assert any("Korea Electronics Technology Institute" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO LICENSE" in d["license"]["repo"] and "README.md" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/cvlab-uos/PaDO"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["repo_link"] == "https://github.com/cvlab-uos/PaDO"
    assert audit["commit"] == "b200709c186819a913bfab7d6733b2e1969f64d8"
    assert "NO LICENSE" in audit["repo_license"] and "README.md" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower() or "placeholder" in audit["notes"].lower()

    mr = d["metrics_results"]
    assert "21.8 RayPQ" in mr["Occ3D_panoptic_Table1"] and "23.5" in mr["Occ3D_panoptic_Table1"]
    assert "+4.3 points" in mr["Occ3D_panoptic_Table1"] and "+24.6%" in mr["Occ3D_panoptic_Table1"]
    assert "37.1 mIoU" in mr["Occ3D_semantic_Table2"] and "43.3 RayIoU" in mr["Occ3D_semantic_Table2"] and "8.3 FPS" in mr["Occ3D_semantic_Table2"]
    assert "42.2 mAP" in mr["nuScenes_detection_Table3"] and "50.4 NDS" in mr["nuScenes_detection_Table3"]
    assert "21.5" in mr["ablations_Tables4-6"] and "36.83->38.17%" in mr["ablations_Tables4-6"] or "36.83→38.17%" in mr["ablations_Tables4-6"]
    assert "79.97 IoU" in mr["PanoBench_CarlaOcc"] and "46.54 mIoU" in mr["PanoBench_CarlaOcc"]
    assert "4x" in mr["Occ3D_semantic_Table2"] or "RTX 4090" in d["method"]["protocol"]
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.16394v1" in source and "b200709c186819a913bfab7d6733b2e1969f64d8" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["panoptic_occupancy_perception"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 20
    assert audit["paper_tables"] == 12 and audit["paper_figures"] == 6

    print("OK: PaDO paper/repo-placeholder contract check (CPU only).")
    print("  arXiv 2612.16394v1 (2026-12-10, 20 pages incl. supp, cs.CV; AAAI 2027 accepted; arXiv nonexclusive-distrib 1.0; Univ Seoul/KETI)")
    print("  repo cvlab-uos/PaDO placeholder only README.md 7 bytes '# PaDO', NO LICENSE (GitHub API null), commit b200709c186819a913bfab7d6733b2e1969f64d8; no code/weights/data; no GPU/CARLA")
    print("  method camera 3D panoptic occupancy: joint detection+occupancy queries, learnable interaction tokens refine image features, occupancy-detection alignment loss; R50 FPN 8x6cams 256x704, medium 2400 occ+644 det+50 tokens")
    print("  results Occ3D-nuScenes 24ep 21.8 RayPQ (+4.3/+24.6% vs HyGE-Occ), 48ep 23.5; semantic 48ep 37.1 mIoU/43.3 RayIoU/8.3 FPS (4.9 with composition); nuScenes val det 42.2 mAP/50.4 NDS (24ep); 4xRTX4090 24ep 2d1h/48ep 4d6h; PanoBench-CarlaOcc in-domain 79.97 IoU/46.54 mIoU")
    print("  caveats perception-only not planner/CARLA closed-loop/fixed-rig6V/S5 work-zone; repo placeholder no code/weights/LICENSE; Occ3D 6cam256x704 not S7 1600x900+radar/LiDAR; camera panoptic occupancy watchlist; 未实测")


if __name__ == "__main__":
    main()
