#!/usr/bin/env python3
"""CPU-only Clutch paper/HTML/project-page metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/clutch")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Clutch")
    assert d["title"] == "Clutch: Reasoning by Consequence with Selective Chain-of-Thought for Driving VLAs"
    assert d["arxiv"] == "2612.06901"
    assert "v1" in d["version"] and "2026-12-04" in d["version"] and "cs.CV" in d["version"]
    assert "19 numbered tables/12 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"] and "no code/weights release" in d["version"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Jacob Yeung" and d["authors"][-1] == "Ke Chen"
    assert "NVIDIA" in d["affiliations"] and "Carnegie Mellon University" in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "No public code/weights/data repository" in d["license"]["repo"]
    assert "Coming soon" in d["license"]["repo"] and "GitHub exact-title search 0" in d["license"]["repo"]
    assert "HUGSIM" in d["license"]["deps"] and "PhysicalAI-AV" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] is None and "Coming soon" in d["code"]["status"]
    assert "4 metadata files" in d["code"]["release_scope"] and "no code/" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No Clutch router" in d["weights"]["available"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert audit["paper_tables"] == 19 and audit["paper_figures"] == 12
    assert audit["paper_html_tables"] == 19 and audit["paper_html_figures"] == 12
    assert audit["paper_date"] == "2026-12-04" and audit["paper_license"] == "CC BY 4.0"
    assert "Coming soon" in audit["repo_status"] and audit["weights_verified"] is False
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2612.06901v1" in source and "project page" in source.lower()
    assert "19 numbered tables/12 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "2026-12-04" in abstract and "CC BY 4.0" in abstract

    mr = d["metrics_results"]
    assert ".234/.238/.238/.259" in mr["hugsim_table1"] and ".341/.330/.360/.369" in mr["hugsim_table1"]
    assert "60.34/61.96/61.96/68.77" in mr["open_loop_table1"]
    assert "90.35/89.90/90.35/91.46" in mr["open_loop_table1"]
    assert "1.93/1.87/1.87/1.41" in mr["open_loop_table1"]
    assert ".189/.208/.213" in mr["must_act_vs_keep_going_table2"]
    assert ".291/.280/.299" in mr["must_act_vs_keep_going_table2"]
    assert "wins 24/24, oracle share 37.3%" in mr["router_ablation_table3"]
    assert "17/24, 4.9%" in mr["router_ablation_table3"] and "dVLM-AD 65%/22%" in mr["router_ablation_table3"]
    assert "15.1%, -0.16, +0.008" in mr["counterfactual_table4"] or "15.1%, −0.16, +0.008" in mr["counterfactual_table4"]
    assert "44.5%, +1.41, +0.045" in mr["counterfactual_table4"]
    assert "No public code/weights/data release" in mr["limits"] and "HUGSIM" in mr["limits"]
    assert "CARLA0.9.16/Bench2Drive0.0.4" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/data release" in comp["blockers"][0]
    assert "HUGSIM" in comp["blockers"][1] and "CARLA0.9.16/Bench2Drive0.0.4" in comp["blockers"][1]
    assert "decodes both CoT and no-CoT trajectories" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert "Clutch" in source and "Clutch" in abstract

    print("OK: Clutch paper/HTML/project-page metadata contract check (CPU only).")
    print("  arXiv 2612.06901v1 (2026-12-04, cs.CV, comments Project Website, no journal ref, HTML 19 numbered tables/12 figures, PDF not downloaded, paper CC BY 4.0; 8 authors Jacob Yeung/Wenyuan Zhang/Nadine Chang/Michael J. Tarr/Deva Ramanan/Jose M. Alvarez/Pichao Wang/Ke Chen; NVIDIA/Carnegie Mellon University; project page jacobyeung.org/clutch)")
    print("  release: no public code/weights/data repo (project page Paper/arXiv/Code buttons disabled 'Coming soon', only Videos active; GitHub exact-title search 0); snapshot 4 metadata files only (no code/ or cpu_check_output.txt); no PDF/GPU/CARLA/weights/data")
    print("  method: six released VLAs + Alpamayo-SFT/CF on HUGSIM 436 scenarios (130 must-act/306 keep-going; 3DGS non-CARLA) + NAVSIM navtest 12,146 / nuScenes val 5,502 / PhysicalAI-AV test 1,500; CoT helps must-act and hurts keep-going; Clutch MLP router uses before/after CoT activations + both trajectories, outcome-weighted BCE, 20 MLP ensemble; Alpamayo-CF trajectory-decoder LoRA rank64 104M + frozen VLM, ~50k each original/no/counterfactual CoT, then GRPO")
    print("  results (paper, 未实测): HUGSIM Clutch Alpamayo 1.5 .259 vs .234 Never/.238 Always; Alpamayo-CF+Clutch .369; NAVSIM Alpamayo-CF+Clutch 91.46 PDMS vs 90.35 Never/BLUE; Table2 those eight VLAs must-act .189/.208/.213 keep-going .291/.280/.299; Table3 Clutch 24/24 wins/37.3% oracle vs BLUE 17/24/4.9%; Table4 Alpamayo-CF follows counterfactual CoT 44.5% vs 15.1%, delta PDMS +1.41, must-act gain +0.045")
    print("  caveats: no code/weights/data; HUGSIM 436 non-CARLA + open-loop only; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; decodes both CoT/no-CoT trajectories every 0.5s step (compute overhead; no latency/GPU report); router trained per VLA with benchmark score gaps; counterfactual only Alpamayo 1.5; S7/S5 VLA selective-CoT/reasoning watchlist; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
