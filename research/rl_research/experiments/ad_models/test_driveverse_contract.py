#!/usr/bin/env python3
"""CPU-only DriveVerse paper/repo/license/code-level check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/driveverse")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    score_py = (REPO / "source/closed_loop/commands/score.py").read_text()
    paper_scores = (REPO / "source/closed_loop/evaluation/paper_scores.py").read_text()
    table = json.loads((REPO / "data/results/table2.json").read_text())
    repro = json.loads((REPO / "table2_repro.json").read_text())
    index = json.loads((REPO / "data/results/score_index.json").read_text())
    tree = [x for x in (REPO / "repo_tree.txt").read_text().splitlines() if x.strip()]
    commit = (REPO / "commit.txt").read_text().strip()

    assert d["model"] == "DriveVerse" and d["arxiv"] == "2612.17071"
    assert "v2" in d["version"] and "13 pages" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 8 and d["authors"][0] == "Tianyi Yang"
    assert "Peking University" in d["affiliations"][0]
    assert "NVIDIA" in d["affiliations"][-1]
    assert "nonexclusive" in d["license"]["paper"]
    assert "no root LICENSE" in d["license"]["repo"]
    assert d["code"]["available"] is True
    assert d["code"]["repo"] == "https://github.com/young-tianyi/driveverse"
    assert d["code"]["commit"] == "f0b734018a42723cdfed383eaff98e3044698648"
    assert d["code"]["commit"] == audit["commit"]
    assert d["code"]["files_tracked"] == 246 and len(tree) == 246
    assert d["code"]["repo_license"] is None and audit["repo_license"] is None
    assert d["code"]["local_code_run"] is True
    assert d["weights"]["downloaded"] is False and d["weights"]["verified"] is False
    assert audit["repo_verified"] is True and audit["repo_tree_entries_api"] == 292
    assert "exactly" in audit["local_cpu_check"] and "table2.json" in audit["local_cpu_check"]
    assert commit == "f0b734018a42723cdfed383eaff98e3044698648|2026-12-12T03:12:51+08:00|Initial commit"
    assert "Young857/DriveVerse-Final90" in readme and "OpenDWM" in readme
    assert "driveverse score" in score_py and "aggregate" in paper_scores
    assert table == repro
    assert table["schema_version"] == "driveverse.score-table.v1" and len(table["policies"]) == 8
    assert len(table["case_ids"]) == 90 and len(index["case_ids"]) == 90
    assert "DriveVerse" in abstract and "90 Waymo-grounded" in abstract and "720" in abstract
    assert "no root code license" in source and "Actual local run" in source and "exactly equals" in source
    assert "not CARLA" in source and "no S5 work-zone" in source
    assert "arXiv nonexclusive-distrib 1.0" in source

    m = d["metrics"]
    t2 = m["benchmark_table2"]
    assert t2["Qwen-Drive-R_SFT"]["OS"] == 33.26 and t2["Qwen-Drive-R_SFT"]["SR"] == 42.22
    assert t2["AnchorReasoning_Qwen3"]["CR"] == 8.89 and t2["AnchorReasoning_Qwen3"]["SR"] == 37.78
    assert t2["Qwen-Drive-R_RL"]["SR"] == 20.00 and t2["Qwen-Drive-R_RL"]["OS"] == 14.70
    assert t2["AnchorReasoning_Cosmos"]["SR"] == 50.00
    by_id = {p["policy_id"]: p for p in table["policies"]}
    assert round(by_id["sft"]["OS"], 4) == 33.2633
    assert round(by_id["sft"]["SR"], 2) == 42.22
    assert round(by_id["anchor_qwen3"]["CR"], 2) == 8.89
    assert round(by_id["rl"]["SR"], 2) == 20.0
    t3 = m["carla_adversarial_actor_table3"]
    assert t3["DriveVerse"]["target_contact"] == 38.89 and t3["DriveVerse"]["TTC_lt_0.5s"] == 55.56
    assert t3["CCFM"]["boundary_violation"] == 16.67
    assert m["bench2drive_reference_table4"]["DriveVerse"] == {"DS": 91.24, "SR": 76.36}
    assert m["bench2drive_reference_table4"]["PDM-Lite"]["DS"] == 86.82
    assert m["vlm_swap_table5_6"]["Bench2Drive_VLM_reference"]["GPT-6-Astra"]["DS"] == 91.24
    assert "47.5%" in m["experience_memory"]["cumulative_discovery_rate"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["carla_main_benchmark"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True
    assert comp["repo_license_clear"] is False and comp["cpu_table2_reproduced"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveVerse paper/repo/license/code-level check (CPU only).")
    print("  arXiv 2612.17071v2 (v1 2026-12-10/v2 2026-12-13, 13 pages, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; PKU/BUPT/Sichuan/UMich/NVIDIA)")
    print("  GitHub young-tianyi/driveverse commit f0b7340... (2026-12-12, 246 tracked files); NO root LICENSE (API None/raw 404)")
    print("  HF Young857/DriveVerse-Final90 not downloaded; OpenDWM/DriveForge/OmniDreams/SimWAM checkpoints external; outer refinement code in progress")
    print("  CPU check: offline driveverse score on released 720 rows -> output exactly equals data/results/table2.json (8 policies x 90 cases)")
    print("  Final90: 90 Waymo-grounded scenarios/720 rollouts SR20-50%/465 failures (64.58%); Qwen-Drive-R(SFT) OS33.26 best; Anchor(Qwen3) CR8.89")
    print("  CARLA adversarial actor 38.89% contact/55.56% TTC<0.5s/0 boundary; Bench2Drive reference DS91.24/SR76.36 vs PDM-Lite86.82/74.40")
    print("  main benchmark 5-camera OpenDWM Waymo/nuScenes video world model not CARLA fixed-rig; CARLA only actor study+Bench2Drive; no 6V/LiDAR/radar/S5")


if __name__ == "__main__":
    main()
