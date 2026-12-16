#!/usr/bin/env python3
"""CPU-only CoDriveD2T paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/codrived2t")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "CoDriveD2T" and d["arxiv"] == "2612.09397"
    assert "v1" in d["version"] and "2026-12-06" in d["version"] and "cs.RO" in d["version"]
    assert "9 pages" in d["version"] and "5 tables" in d["version"] and "6 figures" in d["version"]
    assert "CC BY 4.0" in d["version"] and "© 2027 AAAI" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"] and "AAAI" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "returns 0" in d["license"]["repo"]
    assert "CARLA 0.9.10" in d["license"]["repo"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Zhe Huang" and d["authors"][-1] == "Lei Wang"
    assert any("Chang'an University" in a for a in d["affiliations"])
    assert any("Beihang University" in a for a in d["affiliations"])
    assert any("University of Wollongong" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 9 and audit["paper_tables"] == 5 and audit["paper_figures"] == 6
    assert "CC BY 4.0" in audit["paper_license"] and "AAAI" in audit["paper_license"]
    assert "2612.09397v1" in source and "CARLA" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "CoDriveD2T total 91.87/94.66/0.96/0.84" in mr["table1_without_traffic"]
    assert "CoLMDriver total 88.53/94.05/0.90/0.80" in mr["table1_without_traffic"]
    assert "LC 75.99/83.23/0.89/0.75" in mr["table1_without_traffic"] and "LC 59.21/82.50/0.60/0.50" in mr["table1_without_traffic"]
    assert "CoDriveD2T total 79.34/92.08/0.80/0.76" in mr["table2_with_traffic"]
    assert "CoLMDriver total 77.09/92.02/0.80/0.63" in mr["table2_with_traffic"]
    assert "47.64/96.43/0.49/0.13" in mr["table3_ablations"] and "91.87/94.66/0.96/0.84" in mr["table3_ablations"]
    assert "23.42/1.27/25.95/28.48" in mr["table4_failure_decomposition"]
    assert "2.99/1.20/7.19/16.77" in mr["table4_failure_decomposition"]
    assert "27.56/28.49/26.10/29.13" in mr["table5_efficiency"] and "31.74/32.93/26.80/41.44" in mr["table5_efficiency"]
    assert "CARLA 0.9.10" in mr["limits"] and "no public code/data/weights" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["cooperative_v2x_llm"] is True and comp["carla_0_9_10_closed_loop"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: CoDriveD2T paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.09397v1 (2026-12-06, cs.RO/cs.MA, 9 pages/5 tables/6 figures; abs CC BY 4.0 but PDF footer ©2027 AAAI all rights reserved; Chang'an University/Beihang University/Renmin University/Xreal/University of Wollongong; no venue)")
    print("  paper-only: no code/data/project URL in abs/HTML/PDF; GitHub search CoDriveD2T 0 on 2026-12-16; snapshot 4 metadata files; no weights/data; no GPU/CARLA")
    print("  method: LLM cooperative driving decision-to-trajectory grounding; LCDM Negotiator-Evaluator + distance/braking dual safety evaluator; OBA ordered kinematic stage boundary alignment n=3; STR semantic-guided waypoint residual refinement; PointPillars+V2Xverse training; 20 waypoints at 5Hz; 6xRTX4090; CARLA 0.9.10 closed-loop")
    print("  results (paper): Table1 no traffic CoDriveD2T DS91.87/RC94.66/IS0.96/SR0.84 (IC91.45/93.81/0.96/0.83,LM98.60/100/0.99/0.90,LC75.99/83.23/0.89/0.75) vs CoLMDriver88.53/94.05/0.90/0.80 (LC59.21/82.50/0.60/0.50), Rule-based78.38/91.85/0.80/0.72; Table2 with traffic79.34/92.08/0.80/0.76 vs CoLMDriver77.09/92.02/0.80/0.63; Table3 ablation47.64→77.29→82.02→90.12→91.87; Table4 failure28.48→20.25→17.18→16.77; Table5 sim time27.56 vs31.74s params7.94M vs6.35M")
    print("  caveats cooperative multi-vehicle LLM/CARLA0.9.10 IC/LM/LC study, not CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone; LLM base model/API unspecified; crowded scenarios challenging; paper-only no code/weights; abs CC BY4.0 vs PDF ©2027 AAAI notice; cooperative LLM decision-to-trajectory watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
