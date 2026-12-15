#!/usr/bin/env python3
"""CPU-only Can a Driving World Model Take Both Exits? paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/wm_both_exits")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Can a Driving World Model Take Both Exits?"
    assert d["arxiv"] == "2612.20678"
    assert "v1" in d["version"] and "2026-12-13" in d["version"]
    assert "20 pages" in d["version"] and "7 figures" in d["version"] and "6 tables" in d["version"]
    assert "cs.CV" in d["version"] and "technical report" in d["version"].lower()
    assert "no venue" in d["venue"].lower()
    assert d["authors"] == ["Tianyi Yang", "Jiazhe Wang", "Jianyun Xu"]
    assert any("Hello Robotaxi" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO public repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no public code/weights" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()
    assert "three-stage" in d["method"]["pipeline"].lower() or "Three-stage" in d["method"]["pipeline"]
    assert "60" in d["metrics_results"]["StageI_private"] and "29.67–82.49" in d["metrics_results"]["StageI_private"]
    assert "70/70" in d["metrics_results"]["StageI_public"]
    assert "12.76,14.87" in d["metrics_results"]["StageI_public"]
    assert "1212" in d["metrics_results"]["StageI_public"]
    assert "|J|" in d["metrics_results"]["StageII_theory"] and "Theorem 1" in d["metrics_results"]["StageII_theory"]
    assert "46/280" in d["metrics_results"]["StageIII_vista"] and "46→17" in d["metrics_results"]["StageIII_vista"]
    assert "3→9" in d["metrics_results"]["StageIII_vista"] and "52/54" in d["metrics_results"]["StageIII_vista"]
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.20678v1" in source and "paper-only" in source and "does not change" in source
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["counterfactual_eval_audit"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 20 and audit["paper_tables"] == 6 and audit["paper_figures"] == 7

    print("OK: Can a Driving World Model Take Both Exits? paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.20678v1 (2026-12-13, 20 pages/7 figures/6 tables, technical report, cs.CV/cs.LG/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Hello Robotaxi)")
    print("  paper-only: no public repo/code/weights (GitHub title search 0; companion/optional image program no URL); private WAM v5.2/maps restricted; no nuScenes/Vista/openpilot/GPU/CARLA")
    print("  method three-stage counterfactual identifiability audit: channel sufficiency + four-cell interaction thresholds/theorems + observer reliability/Vista edits")
    print("  results private camera-blind 30m route rule 60/60 paired histories across 29.67–82.49m; public 70 nuScenes sites common interval [12.76,14.87]m and one-column bus rule 70/70; Vista edits 46/280→median 17/280, misses 3→9; night identical motion records")
    print("  caveats private maps/weights restricted, one-dataset public starts, edited inputs OOD, no formal stop rule, failure not cause-identifying, passing not roadworthiness; evaluation audit watchlist; 未实测")


if __name__ == "__main__":
    main()
