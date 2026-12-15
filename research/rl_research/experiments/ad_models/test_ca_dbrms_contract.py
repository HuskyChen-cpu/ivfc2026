#!/usr/bin/env python3
"""CPU-only CA-DBRMs chapter/review contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ca_dbrms")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "CA-DBRMs"
    assert d["arxiv"] == "2612.14304"
    assert "v1" in d["version"] and "2026-12-09" in d["version"]
    assert "16 pages" in d["version"] and "2 figures" in d["version"] and "2 tables" in d["version"]
    assert "cs.AI" in d["version"] and "ATS 2026" in d["version"]
    assert "no journal" in d["venue"].lower() or "no journal/conference" in d["venue"].lower()
    assert len(d["authors"]) == 8 and d["authors"][0] == "Johan Engström" and d["authors"][-1] == "Lukas Brostek"
    assert any("Waymo" in a for a in d["affiliations"]) and any("Leeds" in a for a in d["affiliations"])
    assert any("JARI" in a for a in d["affiliations"]) and any("cogniBIT" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO public repo/code/data" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no CA-DBRM chapter code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()
    assert "8 CA-DBRMs" in d["metrics_results"]["review_models_Table1"]
    assert "JAMA CCDM" in d["metrics_results"]["review_models_Table1"]
    assert "CogniBIT" in d["metrics_results"]["review_models_Table1"]
    assert "UN GTR No. 26" in d["metrics_results"]["regulations_Table2"]
    assert "2027" in d["metrics_results"]["regulations_Table2"]
    assert "SAE J3330" in d["metrics_results"]["regulations_Table2"]
    assert "competent and careful" in d["metrics_results"]["qualitative_conclusions"]
    assert "preventable" in d["metrics_results"]["qualitative_conclusions"].lower()
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.14304v1" in source and "paper-only" in source and "does not change" in source
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["safety_evaluation_reference"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 16 and audit["paper_tables"] == 2 and audit["paper_figures"] == 2

    print("OK: CA-DBRMs paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.14304v1 (2026-12-09, 16 pages/2 figures/2 tables, cs.AI primary/cs.CY/cs.HC/cs.RO; arXiv nonexclusive-distrib 1.0; ATS 2026 breakout-session chapter/preprint; Waymo/Leeds/JRC/JARI/cogniBIT/fka)")
    print("  paper-only: no CA-DBRM chapter repo/code/data/weights (GitHub title search 0); no GPU/CARLA/weights/data")
    print("  content 8 CA-DBRMs (Wang et al./JAMA CCDM/FSM/BMW SCM/Waymo NIEON/Waymo ReD/Nuro/CogniBIT), validation/materials Table 1, regulations/standards Table 2 (UN R157/EU 2022/1426/UN GTR No.26 2027/China GB 44721-2026/UK AV Act 2024/US NHTSA/ISO 34502/IEEE 2846/SAE J3330)")
    print("  conclusions preventable-boundary testing via CA-DBRM simulation; reasonably foreseeable/preventable quadrant; open challenges benchmark definition/data traceability/scope/behavioral completeness/interpretability/validation; qualitative review no experiments")
    print("  caveats no code/model/data; no CARLA/S7 fixed-rig6V/S5 work-zone; cited CA-DBRMs mixed open-code; safety-evaluation watchlist; 未实测")


if __name__ == "__main__":
    main()
