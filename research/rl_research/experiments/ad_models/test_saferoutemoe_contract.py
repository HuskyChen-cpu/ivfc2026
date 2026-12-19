#!/usr/bin/env python3
"""CPU-only SafeRoute-MoE paper/HTML metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/saferoutemoe")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("SafeRoute-MoE")
    assert d["title"] == "SafeRoute-MoE: Safety-Criticality-Aware Deterministic Routing for Real-Time Driving Vision-Language-Action Models"
    assert d["arxiv"] == "2612.03080"
    assert "v1" in d["version"] and "2026-12-02" in d["version"] and "cs.CV" in d["version"]
    assert "23 pages, 7 figures" in d["version"] and "12 numbered tables/7 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Zikun Guo" and d["authors"][-1] == "Rongjin Zou"
    assert "Xinwei Institute of Artificial Intelligence" in d["affiliations"][0]
    assert "Geely Automobile Research Institute" in d["affiliations"][1]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "No public code/weights/data repository found" in d["license"]["repo"]
    assert "Qwen-Drive" in d["license"]["deps"] and "A100" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True and d["code"]["repo"] is None
    assert "exact-title search 0" in d["code"]["status"] and "4 metadata files" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and "exact-title search 0" in audit["repo_status"]
    assert audit["paper_tables"] == 12 and audit["paper_figures"] == 7
    assert audit["paper_html_tables"] == 12 and audit["paper_html_figures"] == 7
    assert audit["paper_date"] == "2026-12-02" and audit["paper_license"] == "CC BY 4.0"
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2612.03080v1" in source and "Xinwei Institute" in source
    assert "12 numbered tables/7 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "CC BY 4.0" in abstract and "2026-12-02" in abstract

    mr = d["metrics_results"]
    assert "77.6±9.0" in mr["diagnosis_table1"] and "61.95±1.28" in mr["diagnosis_table1"]
    assert "26.00% vs correctly routed 11.79%" in mr["diagnosis_table1"]
    assert "7/9" in mr["main_table2"] and "9/12" in mr["main_table2"] and "48/72" in mr["main_table2"]
    assert "14.03" in mr["main_table2"] and "15.94" in mr["main_table2"]
    assert "68.45" in mr["main_table2"] and "76.01" in mr["main_table2"]
    assert "43.20" in mr["main_table2"] and "52.01" in mr["main_table2"]
    assert "41.82" in mr["ablation_table4"] and "27.90" in mr["ablation_table4"]
    assert "13.10% -> cal ECE 7.13%" in mr["temperature_table5"]
    assert "57.87%" in mr["temperature_table5"] and "52.57%" in mr["temperature_table5"]
    assert "29.79" in mr["ood_table6"] and "37.71" in mr["ood_table6"]
    assert ".734" in mr["ood_table6"] and ".698" in mr["ood_table6"]
    assert "ReflexVLA 21.88" in mr["ood_table6"] and "Spat-MoE 23.69" in mr["ood_table6"]
    assert "2.87M" in mr["efficiency_table7_11"] and "1.44/0.66ms" in mr["efficiency_table7_11"]
    assert "17.21" in mr["breakdown_table8"] and "33.24" in mr["breakdown_table8"]
    assert "70.0%" in mr["dataset_table10"] and "42.3%" in mr["dataset_table10"]
    assert "818.1ms" in mr["limits"] and "7,375.7ms" in mr["limits"]
    assert "CARLA0.9.16/Bench2Drive0.0.4" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/data" in comp["blockers"][0]
    assert "SHOT" in comp["blockers"][1] and "not CARLA0.9.16" in comp["blockers"][1]
    assert "Tier XL latencies 818-7376ms" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: SafeRoute-MoE paper/HTML metadata contract check (CPU only).")
    print("  arXiv 2612.03080v1 (2026-12-02, cs.CV, comments 23 pages/7 figures, no journal ref, HTML 12 numbered tables/7 figures, PDF not downloaded, paper CC BY 4.0; 5 authors Zikun Guo/Chongchong Song/Minglan Chen/Jinyou Zhai/Rongjin Zou; Xinwei Institute of AI School of Autonomous Driving + Geely Automobile Research Institute Ningbo)")
    print("  release: no public code/weights/data (no code/project link; GitHub exact-title search 0 2026-12-17); snapshot 4 metadata files only (no code/ or cpu_check_output.txt); no PDF/GPU/CARLA/weights/data")
    print("  method: SHOT sudden-hazard diagnosis (nuScenes key frames 15,106: 8,717/1,683/4,706; test 1,399 hazards behind static occluders +1,399 ctrl+1,908 clean) + HIDE 400 + real nuScenes 501 + 5-fold CV; SafeRoute-MoE head 2.32-2.87M params: 4-query spatial-attention criticality gate + quadratic tail-margin regularizer, deterministic override p_crit>theta activates isolated E_safe excluded from load balancing (3 skill experts), post-hoc float64 validation temp scaling; frozen Qwen-Drive/AutoVLA/Impromptu-VLA front-camera tokens at Tiers S d0/M d8/L d16/XL d32-36; metrics Col@2%FB/Haz-Ctrl AUC/Clean-Ctrl ADE/FPR/ECE; 3 seeds, scene-cluster bootstrap, Holm McNemar")
    print("  results (paper, 未实测): semantic MoE misroutes 77.6-85.3% sudden hazards/spatial 50.2-60.1%, Tier M misrouted collide 26.00% vs 11.79%; SafeRoute Qwen T-L 14.03 vs MoD15.94; AutoVLA T-M 68.45 vs ReflexVLA76.01 (-7.55pp); Impromptu T-L 43.20 vs MoD52.01 (-8.82pp), AUC .847->.887; lowest Col 7/9 real-time settings, highest AUC 9/12, 48/72 Holm significant; head 2.87M total/2.19M routine/0.95M emergency active, 160.0/79.4M FLOPs, 1.44/0.66ms p50, 13.3MB infer; ECE mean 13.10->7.13% but val-cal Col 57.87 vs oracle52.57")
    print("  caveats: Tier XL latency 818.1/2187.9/7375.7ms saturates heads; HIDE glare regression T-L 37.71 vs Spat24.38, real nuScenes AUC .734/.698 vs .828/.796; val/test ctrl share mismatch 70.0% vs 42.3%; SHOT open-loop static-occluder frames, not closed-loop/CARLA; no code/weights/data; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; S7/S5 sudden-hazard/safety-routing watchlist; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
