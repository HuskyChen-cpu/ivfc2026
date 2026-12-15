#!/usr/bin/env python3
"""CPU-only Work-Zone Inspection paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/work_zone_inspection")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Standards-Guided Agentic AI Work-Zone Inspection"
    assert d["title"] == "Standards-Guided Agentic AI for Work-Zone Inspection Using Connected Vehicle Data"
    assert d["arxiv"] == "2612.20481"
    assert "v1" in d["version"] and "2026-12-13" in d["version"]
    assert "16 pages" in d["version"] and "7 tables" in d["version"] and "4 figures" in d["version"]
    assert "cs.RO" in d["version"] and "cs.AI" in d["version"] and "cs.CV" in d["version"] and "eess.SY" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 10 and d["authors"][0] == "Shixiao Liang" and d["authors"][-1] == "David Noyce"
    assert any("Wisconsin" in a for a in d["affiliations"]) and any("Texas A&M" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no public repo" in d["license"]["repo"] and "0 matches" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["project_page"] is None
    assert audit["commit"] is None and "paper-only" in audit["notes"].lower()
    assert "GitHub" in audit["notes"] and "search0" in audit["notes"]
    assert "86.7%" in abstract and "92.2%" in abstract and "66.2%" in abstract
    assert "paper-only" in abstract.lower() and "no CARLA" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "CC BY 4.0" in source and "2612.20481v1" in source
    assert "MUTCD" in source and "no code/KG" in source
    assert "CARLA0.9.16" in source and "does not change" in source and "未实测" in source

    mr = d["metrics_results"]
    t3 = mr["retrieval_requirement_extraction_Table3"]
    assert "86.7%" in t3["KG_plus_BM25"] and "280" in t3["KG_plus_BM25"] and "136" in t3["KG_plus_BM25"] and "60.4%" in t3["KG_plus_BM25"]
    assert "86.7%" in t3["KG_plus_Dense"] and "311" in t3["KG_plus_Dense"] and "149" in t3["KG_plus_Dense"] and "66.2%" in t3["KG_plus_Dense"]
    assert "236" in t3["KG_only"] and "137" in t3["KG_only"] and "60.9%" in t3["KG_only"]
    assert "15.6%" in t3["BM25_only"] and "50" in t3["BM25_only"] and "21" in t3["BM25_only"] and "9.3%" in t3["BM25_only"]
    assert "26.7%" in t3["Dense_only"] and "57" in t3["Dense_only"] and "37" in t3["Dense_only"] and "16.4%" in t3["Dense_only"]
    assert "71.1pp" in t3["note"] and "60.0pp" in t3["note"] and "225" in t3["note"]
    t4 = mr["per_scene_KG_Dense_Table4"]
    assert "81.3%" in t4["WZ01"] and "77.3%" in t4["WZ01"] and "78.7%" in t4["WZ01"]
    assert "70.0%" in t4["WZ02"] and "61.4%" in t4["WZ02"] and "64.3%" in t4["WZ02"]
    assert "48.8%" in t4["WZ03"] and "45.0%" in t4["WZ03"] and "40.0%" in t4["WZ03"]
    assert "all15" in t4["note"]
    t5 = mr["per_model_KG_Dense_Table5"]
    assert "82.2" in t5["GPT-6 Astra"] and "68.9" in t5["GPT-5.6 Luna"]
    assert "75.6" in t5["GPT-5.6 Sol"] and "51.1" in t5["GPT-4.1"] and "53.3" in t5["Qwen3-VL-32B Thinking"]
    assert "+5.8pp" in t5["note"] and "+5.7pp" in t5["note"] and "+2.2 to+7.8pp" in t5["note"]
    t7 = mr["assessment_coverage_Table7"]
    assert "coverage94.7%" in t7["WZ01"] and "coverage100.0%" in t7["WZ02"] and "coverage81.8%" in t7["WZ03"]
    assert t7["average_coverage"] == "92.2%"
    cd = t7["case_details"]
    assert "270.8/249.8/219.4ft" in cd and "158.7ft" in cd and "140.9ft" in cd
    assert "284.3/258.3ft" in cd and "12.57m" in cd and "41.02m" in cd and "44.56m" in cd
    assert "3.54m/7.95%" in cd and "6K.01" in cd and "6H.02" in cd
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is True
    assert comp["code_available"] is False and comp["work_zone_inspection"] is True
    assert "watchlist" in comp["s7_role"] and "no carla s5 work-zone" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]
    assert (REPO / "FACTS.json").exists() and not (REPO / "code").exists()

    print("OK: Work-Zone Inspection paper/license/contract check (CPU only).")
    print("  arXiv 2612.20481v1 (2026-12-13, 16 pages/4 figures/7 tables, cs.RO primary/cs.AI/cs.CV/eess.SY; CC BY 4.0; no venue; UW-Madison/Texas A&M)")
    print("  paper-only: no public repo/code/KG/checklists/weights/project URL found (GitHub search 0); data from 2 Lincoln sedans/3 Wisconsin work zones not released")
    print("  four-stage standards-guided agentic AI work-zone inspection (MUTCD 11th + Wisconsin manual KG; layout selection/retrieval+requirements/evidence assessment/report)")
    print("  results: KG candidate recall 86.7% vs BM25 15.6%/Dense 26.7%; KG+Dense final reference coverage 66.2%; GPT-6 Astra highest 82.2%; assessment coverage 94.7/100/81.8% avg 92.2%")
    print("  real-world inspection not CARLA/planner/S5 teacher; no S7 fixed-rig6V+radar/LiDAR; GPT-5.6 Luna/Sol/GPT-4.1/GPT-6 Astra/Qwen3-VL-32B; watchlist; 未实测")


if __name__ == "__main__":
    main()
