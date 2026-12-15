#!/usr/bin/env python3
"""CPU-only BATPriors paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/batpriors")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "BATPriors" and d["arxiv"] == "2612.13257"
    assert "v1" in d["version"] and "2026-12-08" in d["version"]
    assert "11 pages" in d["version"] and "3 tables" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 10 and d["authors"][0] == "Haojie Gui" and d["authors"][-1] == "Shen Li"
    assert any("Chongqing University" in a for a in d["affiliations"])
    assert any("Tsinghua University" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "no public repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "92.7" in abstract and "89.3" in abstract and "NAVSIM" in abstract
    assert "Qwen2.5-0.5B" in source and "DINOv2" in source and "SigLIP" in source
    assert "DriveSuprim" in source and "Driving on registers" in source
    assert "no S5" in source or "not S5" in source
    assert "arXiv nonexclusive-distrib 1.0" in source

    v1 = d["metrics"]["navsim_v1_navtest_12146_scenes"]
    assert v1["PDMS"] == 92.7 and v1["NC"] == 98.9 and v1["DAC"] == 99.1
    assert v1["TTC"] == 96.5 and v1["C"] == 99.7 and v1["EP"] == 87.7
    assert "SparseDriveV2 92.0" in v1["note"]
    v2 = d["metrics"]["navsim_v2_navtest"]
    assert v2["EPDMS"] == 89.3 and v2["NC"] == 98.9 and v2["DAC"] == 99.0
    assert v2["DDC"] == 98.8 and v2["TLC"] == 100.0 and v2["EP"] == 90.4
    assert v2["TTC"] == 98.5 and v2["LK"] == 94.1 and v2["HC"] == 97.6 and v2["EC"] == 65.7
    ab = d["metrics"]["ablations"]
    assert "83.7" in ab["prior_variants_without_geometry_refinement"] and "89.0" in ab["prior_variants_without_geometry_refinement"]
    assert "92.0" in ab["selector"] and "91.4" in ab["selector"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["navsim_planner"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: BATPriors paper/license/contract check (CPU only).")
    print("  arXiv 2612.13257v1 (2026-12-08, 11 pages/5 figures/3 tables, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Chongqing Univ/Tsinghua)")
    print("  paper-only: no public code/weights/project URL; GitHub title search 0 matches; 4x RTX A6000; 3-stage training")
    print("  Qwen2.5-0.5B LoRA + frozen DINOv2/SigLIP multi-layer VLM features -> 9 behavior queries (3 lateral x 3 longitudinal) -> priors")
    print("  geometry-aware BEV diffusion refinement (8 waypoints, vehicle-footprint sampling) + hybrid internal/external scorer (Driving on registers [14])")
    print("  NAVSIM v1 navtest PDMS 92.7 (NC98.9/DAC99.1/TTC96.5/C99.7/EP87.7); +0.7 vs SparseDriveV2 92.0; +1.5 vs DiffusionDriveV2 91.2")
    print("  NAVSIM v2 navtest EPDMS 89.3 (NC98.9/DAC99.0/DDC98.8/TLC100.0/EP90.4/TTC98.5/LK94.1/HC97.6/EC65.7); +0.4 vs EponaV2 88.9")
    print("  NAVSIM v1/v2 non-reactive only; no CARLA/6V/radar/LiDAR/S5; planning SOTA watchlist; 未实测")


if __name__ == "__main__":
    main()
