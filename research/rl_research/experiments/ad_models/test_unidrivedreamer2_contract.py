#!/usr/bin/env python3
"""CPU-only UniDriveDreamer2 paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/unidrivedreamer2")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "UniDriveDreamer2" and d["arxiv"] == "2612.20349"
    assert "v1" in d["version"] and "2026-12-13" in d["version"]
    assert "30 pages" in d["version"] and "14 figures" in d["version"] and "8 tables" in d["version"]
    assert "cs.CV" in d["version"] and "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 15 and d["authors"][0] == "Ziang Cui" and d["authors"][-1] == "Zheng Zhu"
    assert any("GigaAI" in a for a in d["affiliations"]) and any("Tsinghua" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO public UniDriveDreamer2 repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no UniDriveDreamer2 code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()
    assert "FID 2.63" in abstract and "FVD 10.31" in abstract and "0.18" in abstract and "0.028" in abstract
    assert "67.71" in abstract and "68.02" in abstract and "+0.31" in abstract
    assert "ray-aware temporal VAE" in abstract and "surface-ray" in abstract
    assert "3 bidirectional bridges" in abstract or "three bidirectional bridges" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "2612.20349v1" in source and "paper-only" in source and "does not change" in source

    mr = d["metrics_results"]
    t1 = mr["nuScenes_TableI"]
    assert "FID2.63/FVD10.31/10^4×MMD0.18/JSD0.028" in t1 and "2.81/11.44/0.27/0.039" in t1
    assert "6.41%" in t1 and "9.88%" in t1 and "28.21%" in t1 and "33.33%" in t1
    t2 = mr["downstream_TableII"]
    assert "67.71/NDS70.71" in t2 and "68.02/NDS70.87" in t2 and "+0.31/+0.16" in t2
    ab = mr["ablations"]
    assert "0.182202" in ab and "0.180014" in ab and "0.178985" in ab and "0.208492" in ab
    assert "3.18" in ab and "2.67" in ab and "2.63" in ab and "17.30%" in ab and "23.63%" in ab
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["joint_rgb_lidar_generation"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 30 and audit["paper_tables"] == 8 and audit["paper_figures"] == 14

    print("OK: UniDriveDreamer2 paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.20349v1 (2026-12-13, 30 pages/14 figures/8 tables, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; GigaAI/PKU/Tsinghua/Chery)")
    print("  paper-only: no UniDriveDreamer2 repo/code/weights/data (GitHub title search 0); no nuScenes/Waymo/GPU/weights/data")
    print("  method geometry-guided dual-stream diffusion RGB Video DiT + BEV LiDAR DiT with 3 bidirectional bridges; LiDAR ray-aware temporal VAE+surface-ray decoding+pose-local attention/physical RoPE; RGB history+ring CVA")
    print("  results nuScenes FID2.63/FVD10.31/MMD0.18/JSD0.028 vs UniDriveDreamer2.81/11.44/0.27/0.039 (-6.41/-9.88/-28.21/-33.33%); +5000 generated mAP67.71->68.02/NDS70.71->70.87")
    print("  caveats quantitative nuScenes-only/Waymo qualitative; future maps/3D boxes/ego poses supplied at inference; small downstream gain; offline generative sensor synthesis not planner/CARLA0.9.16/S7 fixed-rig6V/S5; RGB+LiDAR generation watchlist; 未实测")


if __name__ == "__main__":
    main()
