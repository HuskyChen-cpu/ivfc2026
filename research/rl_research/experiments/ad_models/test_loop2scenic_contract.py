#!/usr/bin/env python3
"""CPU-only Loop2Scenic paper/project-page/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/loop2scenic")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Loop2Scenic" and d["arxiv"] == "2612.02878"
    assert "v1" in d["version"] and "35 pages" in d["version"] and "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 9 and d["authors"][0] == "Yuan Gao"
    assert "Technical University of Munich" in d["affiliations"][0]
    assert "University College London" in d["affiliations"][1]
    assert "nonexclusive" in d["license"]["paper"]
    assert "We plan to release the implementation in the future" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["code"]["project_page"] == "https://tum-avs.github.io/Loop2Scenic/"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "scenario-gen/eval watchlist" in audit["notes"]
    assert "100%" in abstract and "80.2" in abstract and "250" in abstract
    assert "We plan to release the implementation in the future" in source
    assert "Scenic 3.1.0" in source and "CARLA 0.9.16" in source and "CARLA 0.9.15" in source
    assert "no S5 work-zone" in source or "no S5" in source
    assert "arXiv nonexclusive-distrib 1.0" in source

    m = d["metrics"]
    t2 = m["generation_table2_Qwen3.8_Max_250queries"]
    assert t2["Chat2Scenic"] == {"GSR": 100.0, "CSR": 65.2, "RT_s": 1274, "tokens": 74893, "SQ": 83.6, "FA": 54.5}
    assert t2["Loop2Scenic_5rounds"]["CSR"] == 100.0 and t2["Loop2Scenic_5rounds"]["FA"] == 80.2
    assert t2["Loop2Scenic_5rounds"]["RT_s"] == 1085 and t2["Loop2Scenic_5rounds"]["tokens"] == 279516
    assert t2["Loop2Scenic_3rounds"]["FA"] == 79.0 and t2["Loop2Scenic_0rounds"]["FA"] == 70.5
    sb = m["safebench_criticality"]
    assert sb["Loop2Scenic_mean_OS_5rounds"] == 0.725 and sb["Loop2Scenic_mean_OS_3rounds"] == 0.737
    assert "2.7-14.1%" in sb["matched_query_policy_averaged_OS_reduction_5round_vs_baselines"]
    cl = m["closed_loop_VLA_RL_table4_5rounds"]
    assert cl["non_reactive"]["ORION"]["DS"] == 48.2 and cl["non_reactive"]["ORION"]["SR"] == 19.6
    assert cl["non_reactive"]["SimLingo"]["DS"] == 39.6 and cl["non_reactive"]["SimLingo"]["SR"] == 23.6
    assert cl["non_reactive"]["OpenDriveVLA"]["DS"] == 28.8 and cl["non_reactive"]["OpenDriveVLA"]["SR"] == 7.6
    assert cl["reactive"]["ORION"]["DS"] == 49.2 and cl["reactive"]["ORION"]["SR"] == 20.8
    assert cl["reactive"]["SimLingo"]["DS"] == 39.9 and cl["reactive"]["SimLingo"]["SR"] == 24.6
    assert cl["reactive"]["OpenDriveVLA"]["DS"] == 28.2 and cl["reactive"]["OpenDriveVLA"]["SR"] == 7.2
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["scenario_generation_eval"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: Loop2Scenic paper/project-page/license/contract check (CPU only).")
    print("  arXiv 2612.02878v1 (2026-12-01, 35 pages; cs.CV; arXiv nonexclusive-distrib 1.0; no venue; TUM/UCL)")
    print("  project page tum-avs.github.io/Loop2Scenic; no GitHub/HF; implementation planned future release; no code/weights/prompts")
    print("  multimodal query->Qwen3.8-Max interpreter->layered DSL->RAG(200 seeds/922 snippets)->Scenic3.1.0/CARLA0.9.16->VLM critic, max5 rounds")
    print("  250 queries/5 modalities: 5-round GSR/CSR 100%, FA 80.2% (vs Chat2Scenic 54.5%); RT 1085s/279,516 tokens per query; 0/1/3/5-round FA 70.5/75.7/79.0/80.2")
    print("  SafeBench 5-round OS 0.725 (3-round 0.737; baselines 0.754-0.830); matched policy-avg OS 2.7-14.1% lower; 250 scenarios")
    print("  CARLA0.9.15 closed-loop (500 episodes/policy/mode): 5-round non-reactive SimLingo39.6/23.6, ORION48.2/19.6, OpenDriveVLA28.8/7.6; reactive 39.9/24.6, 49.2/20.8, 28.2/7.2")
    print("  3->5 rounds lowers DS1.9-5.1/SR0.2-6.0; Qwen3.8 API/shared critic/no code/no 6V-radar/S5; CARLA scenario-gen/eval watchlist")


if __name__ == "__main__":
    main()
