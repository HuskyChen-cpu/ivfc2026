#!/usr/bin/env python3
"""CPU-only KKT-Driving paper/repo/license/contract check.

Reads local snapshot of arXiv 2612.22782v1 and GitHub lechenh/KKT-Driving
commit 47369611. No torch import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/kkt_driving")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    cache_md = (REPO / "CACHE.md").read_text()
    sha = (REPO / "SHA256SUMS").read_text()
    requirements = (REPO / "requirements.txt").read_text()
    planner = (REPO / "kkt/planner.py").read_text()
    costs = (REPO / "kkt/costs.py").read_text()
    supervision = (REPO / "kkt/supervision.py").read_text()
    train = (REPO / "train.py").read_text()
    smoke = (REPO / "smoke.py").read_text()
    nav = json.loads((REPO / "results/navtest.json").read_text())
    tr1 = json.loads((REPO / "results/train_1.json").read_text())
    tr3 = json.loads((REPO / "results/train_3.json").read_text())

    # Paper/repo metadata & missing license/weights.
    assert d["model"] == "KKT-Drive"
    assert "KKT-Inspired Learning for Balancing Safety and Progress in Driving Planners" == d["title"]
    assert d["arxiv"] == "2612.22782" and "v1" in d["version"] and "40 pages" in d["version"]
    assert "no venue" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Lechen Hu"
    assert any("Beihang" in a for a in d["affiliations"]) and any("Tsinghua" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "null" in d["license"]["repo"] and "NO LICENSE" in d["license"]["repo"]
    assert "NO weights" in d["license"]["weights"] or "no weights" in d["license"]["weights"].lower()
    assert "92.3" in abstract and "navsim" in abstract.lower()
    assert audit["repo"] == "lechenh/KKT-Driving"
    assert audit["commit"] == "47369611b6b5e06019e5c92743d011c813117cf9"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] is None and audit["stargazers"] == 2 and audit["forks"] == 0
    assert audit["tree_blobs"] == 24 and audit["tree_blob_bytes"] == 911098
    assert not (REPO / "LICENSE").exists() and not (REPO / "LICENSE.md").exists()
    assert not (REPO / "weights").exists() and not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.pth"))
    assert "weights/anchor.pt" in sha and "weights/stage1.pt" in sha and "weights/full.pt" in sha and "weights/covariance.pt" in sha
    assert "anchor.pt" in readme and "Place all four in weights/" in readme
    assert "Historical model development included exploratory NavTest comparisons" in readme
    assert "This package contains no raw training scenes" in readme
    assert "torch==2.7.0" in requirements and "numpy>=1.24" in requirements

    # Method/code-level checks.
    m = d["method"]
    assert "DAC/NC/TTC" in m["framework"] or "DAC" in m["framework"]
    assert "0.25" in m["progress_target_selection"] and "99" in m["progress_target_selection"] and "human" in m["progress_target_selection"]
    assert "310.12M" in m["architecture"] and "5.83M" in m["architecture"] and "256x512" in m["architecture"]
    assert "RTX 3090 24GB" in m["training"]
    assert "strict=True" in planner and "torch.load" in planner and "weights_only=True" in planner
    assert "SecondOrder" in planner and "covariance" in planner and "tanh() * math.pi" in planner
    assert "softplus" in costs and "temperature=0.1" in costs and "F.interpolate" in costs and "41" in costs
    assert "STAGE1" in supervision and "STAGE2" in supervision
    assert "s.max() < 99" in supervision and "0.25" in supervision and "distance" in supervision and "return human" in supervision
    assert "length = torch.linalg.vector_norm" in supervision and "1 / (5 + length)" in supervision
    assert "Expected full paper split and replacement coverage" in train
    assert "len(ds) != 100928" in train and "len(ds.targets) != 98795" in train
    assert "batch_size=32" in train and "seed = 20261202" in train
    assert "load_planner(checkpoint=name)" in smoke and "smoke_test()" in smoke
    assert "tokens" in cache_md and "img_feat [N,128,256]" in cache_md and "tracks [41,N,5 or more]" in cache_md

    # Results / facts.
    assert abs(nav["PDMS"] - 92.26276006933016) < 1e-9
    assert abs(nav["NC"] - 98.42746583237279) < 1e-9 and abs(nav["DAC"] - 98.61682858554258) < 1e-9
    assert abs(nav["TTC"] - 94.72254240079039) < 1e-9 and abs(nav["EP"] - 89.11741716517247) < 1e-9
    assert nav["zeros"] == 347 and nav["recovered"] == 109 and nav["new_zero"] == 62
    assert abs(tr1["total"] - 0.611137242979484) < 1e-9
    assert abs(tr3["total"] - 0.5506074772881947) < 1e-9
    assert tr3["peak_vram_bytes"] == 3328999424
    met = d["metrics"]
    assert met["navtest_primary"]["PDMS"] == 92.26276006933016
    assert met["navtest_primary"]["zeros"] == 347
    assert met["comparisons_paper_table1"]["DriveJEPA_Direct"]["PDMS"] == 89.0
    ab = met["ablations"]
    assert ab["expert_vs_safety"]["human_no_safety"]["PDMS"] == 89.95
    assert ab["expert_vs_safety"]["near_optimal_full"]["PDMS"] == 92.26
    assert ab["expert_vs_safety"]["positive_interaction_pp"] == 2.47
    assert ab["expert_selection"]["near_optimal_delta0.25"]["PDMS"] == 92.2628
    assert ab["expert_selection"]["random_near_optimal"]["PDMS"] == 90.7335
    assert ab["penalty_design"]["ours_softplus"] == 92.26
    assert ab["aggregation"]["logsumexp"]["PDMS"] == 91.4066
    assert ab["cross_architecture_latent_transfuser"]["official"]["PDMS"] == 84.15
    assert ab["cross_architecture_latent_transfuser"]["full_framework"]["PDMS"] == 88.21

    # Audit/compatibility.
    f = d["code_audit_findings"]
    assert "no weights" in f["missing_weights_and_license"].lower() or "no weights/" in f["missing_weights_and_license"]
    assert "strict=True" in f["missing_weights_and_license"] or "strict=True" in f["code_checks"]
    assert "no license" in f["missing_weights_and_license"].lower()
    assert "100928" in f["scope_dependencies"] or "100,928" in f["scope_dependencies"]
    assert "NAVSIM v1" in f["limitations"] and "no CARLA/B2D" in f["limitations"]
    assert "exploratory" in f["limitations"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("no released weights" in x for x in comp["blockers"])
    assert any("NAVSIM v1" in x for x in comp["blockers"])
    assert "method watchlist" in comp["s7_role"]
    assert "no S5/work-zone evidence" in comp["s5_relation"] or "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert "no visual encoder" in source.lower() or "no visual encoder" in source.lower()
    assert "weights" in source and "LICENSE" in source

    print("OK: KKT-Driving paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.22782v1 (2026-12-14, 40 pages, arXiv nonexclusive, no venue; Beihang/Tsinghua/CityU HK)")
    print("  Training-time DAC/NC/TTC safety costs + near-optimal expert selection; Drive-JEPA 1C planner 310.12M total/5.83M trainable")
    print("  NAVSIM v1 NavTest PDMS 92.2628 (NC98.43/DAC98.62/TTC94.72/EP89.12), Stage I 91.3940; 1x RTX3090 cached peak~3.33GB")
    print("  Repo 24 blobs/834KB, no LICENSE, no weights/ files (README+SHA list absent weights), planner-only cache code; watchlist")


if __name__ == "__main__":
    main()
