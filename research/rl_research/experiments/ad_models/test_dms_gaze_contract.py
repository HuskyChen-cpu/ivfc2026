#!/usr/bin/env python3
"""CPU-only personalizable supervisory gaze DMS paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/dms_gaze")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Personalizable Supervisory Gaze DMS" and d["arxiv"] == "2612.20986"
    assert "v1" in d["version"] and "2026-12-13" in d["version"] and "12 pages" in d["version"]
    assert "cs.HC" in d["version"] and "cs.RO" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"] and "IEEE" in d["license"]["paper"]
    assert d["authors"] == ["Jaeyoon Kim", "Junmin Wang"]
    assert any("University of Texas at Austin" in a for a in d["affiliations"])
    assert "NO public repo/code/weights/data" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no public DMS repo/code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()

    mr = d["metrics_results"]
    assert "R2 0.8000" in mr["model_validation"] and "0.688-0.887" in mr["model_validation"]
    assert "0.976±0.057" in mr["model_validation"] and "0.733±0.125" in mr["model_validation"]
    assert "all 24 cyclist" in mr["aggregate_detection"] and "all 24 secondary-task" in mr["aggregate_detection"]
    assert "3 FP among 84" in mr["aggregate_detection"] and "13/14" in mr["aggregate_detection"]
    t5 = mr["matched_comparison_TableV"]
    assert "1/53 vs 18/53" in t5 and "2/53 vs 24/53" in t5 and "3/27" in t5 and "12/27" in t5
    t6 = mr["ablation_TableVI"]
    assert "normalFP3/84, cyclist24/24, secondary24/24, AUX13/14" in t6
    assert "15/84, 16/24, 15/24, 9/14" in t6
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.20986v1" in source and "paper-only" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["driver_monitoring_safety"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 12 and audit["paper_tables"] == 6 and audit["paper_figures"] == 6

    print("OK: DMS supervisory gaze paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.20986v1 (2026-12-13, 12 pages/6 figures/6 tables, cs.HC/cs.RO; arXiv nonexclusive-distrib 1.0 + IEEE submission notice; UT Austin)")
    print("  paper-only: no public DMS repo/code/weights/data (GitHub title search 0; no code/data URL); 12-driver fixed-base simulator study not released; no GPU/CARLA")
    print("  method 5 gaze indicators (CCF/MSR/ORR/COV/DSE), driver-specific observed model + curvature/speed physics nominal baseline f_n(r,v), bootstrap uncertainty, probability-ratio evidence accumulation, context prior/directional thresholds")
    print("  results 12 drivers: 24/24 cyclist + 24/24 secondary detected, 3/84 normal FP (3.6%), 13/14 Aux (92.9%); TableV proposed vs residual/RBF-SVM/IF and 55kph eval; TableVI ablations; held-out 55kph agreement straight0.976/r30 0.992/r20 0.870/r10 0.733")
    print("  caveats simulator-only/limited scenarios/excludes weather-friction-traffic density/no code/data; human-automation DMS watchlist; not planner/CARLA/S7 fixed-rig6V/S5 work-zone; 未实测")


if __name__ == "__main__":
    main()
