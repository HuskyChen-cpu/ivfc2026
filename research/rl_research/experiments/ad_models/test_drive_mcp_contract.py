#!/usr/bin/env python3
"""CPU-only DriveMCP paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drive_mcp")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "DriveMCP" and d["arxiv"] == "2609.17247"
    assert "v2" in d["version"] and "2026-12-13" in d["version"] and "v1 2026-09-15" in d["version"]
    assert "12 pages" in d["version"] and "5 figures" in d["version"] and "4 tables" in d["version"]
    assert "cs.RO" in d["version"] and "Submitted to IEEE T-ITS" in d["version"]
    assert "no acceptance" in d["venue"].lower() or "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 3 and d["authors"][0] == "Farzad Nadiri" and d["authors"][-1] == "Ahmad B. Rad"
    assert any("Simon Fraser University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no official DriveMCP repo/code/weights" in d["license"]["repo"]
    assert "0 matches" in d["license"]["repo"] and "farzadnadiri/Peykan" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "metadata/PDF" in audit["notes"]
    assert "86.9%" in abstract and "89.1%" in abstract and "84.4%" in abstract and "5.6%" in abstract
    assert "metadata" in abstract.lower() and "caveat" in abstract.lower()
    assert "no S5 work-zone" in abstract and "does not change" in abstract and "未实测" in abstract
    assert "nonexclusive-distrib 1.0" in source and "CARLA 0.9.16" in source
    assert "metadata/PDF" in source and "960×540" in source and "1280×720" in source
    assert "no S5 work-zone" in source or "no S5" in source

    mr = d["metrics_results"]
    ho = mr["heldout_task_completion_table3_107_tasks_13_families"]
    assert "93/107 = 86.9%" in ho["DriveMCP"] and "51/107 = 47.7%" in ho["fixed_routing"]
    assert "68/107 = 63.6%" in ho["sequenced_rule_planner"]
    assert "83/107 = 77.6%" in ho["no_plan_revision"] and "70/107 = 65.4%" in ho["no_task_memory"]
    reg = mr["carla_0_9_16_Reg_CONTEXT_regulatory_applicability"]
    assert reg["DriveMCP_applicable_limit_correctness"] == "89.1%" and reg["Classic_ADAS_plus"] == "65.8%"
    assert "p=0.004" in reg["difference"] and "1.49" in reg["infractions_per_10km"] and "2.84" in reg["infractions_per_10km"]
    assert "50.1%" in reg["context_pack_ablation"] and "89.9%" in reg["fixed_routing"] and "22.3%" in reg["unenhanced_Classic_ADAS"]
    pro = mr["carla_proactive_advice_table4"]
    assert "early 5.6%" in pro["Reactive_DriveMCP"] and "early 84.4%" in pro["Proactive_DriveMCP_rule_timer"]
    assert "lead24.9s" in pro["Proactive_DriveMCP_rule_timer"] and "post-drop0.43km/h" in pro["Proactive_DriveMCP_rule_timer"]
    assert "78.8pp" in pro["amended_deterministic_timer"] and "amendment" in pro["amended_deterministic_timer"]
    assert "84.2%" in pro["robustness_PRO_ROBUST"] and "73.1%" in pro["robustness_PRO_ROBUST"] and "77.6%" in pro["robustness_PRO_ROBUST"]
    assert "22.8%" in pro["limitations"]
    sec = mr["secondary_comparisons"]
    assert "54.7%" in sec["VLM_sign_reader_substitution"] and "37.6%" in sec["VLM_sign_reader_substitution"]
    assert "0.39->2.14" in sec["VLM_sign_reader_substitution"]
    assert "41.2%" in sec["retrieval_71_queries"] and "15.5%" in sec["retrieval_71_queries"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["carla_version"] == "0.9.16"
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["regulatory_adas"] is True and comp["proactive_advice"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveMCP paper/license/contract check (CPU only).")
    print("  arXiv 2609.17247 (v1 2026-09-15/v2 2026-12-13; PDF 12 pages/5 figures/4 tables, cs.RO; arXiv nonexclusive-distrib 1.0; Submitted IEEE T-ITS; SFU)")
    print("  paper-only: no official DriveMCP repo/code/weights/project URL (GitHub search 0); only external Peykan telemetry repo referenced; rulepacks/YOLOv8s/OSM routes not released")
    print("  metadata/PDF mismatch flagged: arXiv abs page shows older DriveLM/VLM/RSS abstract/title; PDF v2 has regulation-aware 107-task/CARLA0.9.16 results")
    print("  agentic ADAS supervisor: typed MCP Rules/Weather/Peykan/OSM, bounded deterministic evidence planner, electronic horizon, separate deterministic braking gate, human in control")
    print("  results: held-out107 tasks 86.9% vs47.7% fixed/63.6% sequenced; CARLA0.9.16 REG-CONTEXT 89.1% vs65.8% ClassicADAS+, infractions1.49 vs2.84/10km; PROACTIVE early84.4% vs5.6% reactive")
    print("  limitations simulated driver/rendered signs/13 families/10 seed blocks/same-renderer YOLOv8s/amended comparison/VLM sign reader54.7%/37.6% miss; front cameras960x540+1280x720 not S7 fixed-rig6V+LiDAR/radar; CARLA0.9.16 but ADAS supervisor not planner; no S5 work-zone; regulatory/proactive watchlist; 未实测")


if __name__ == "__main__":
    main()
