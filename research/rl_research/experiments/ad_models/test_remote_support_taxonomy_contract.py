#!/usr/bin/env python3
"""CPU-only Remote Support Taxonomy paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/remote_support_taxonomy")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Remote Support Taxonomy" and d["arxiv"] == "2612.13616"
    assert "v1" in d["version"] and "2026-12-08" in d["version"] and "21 pages" in d["version"]
    assert "9 tables" in d["version"] and "3 figures" in d["version"] and "cs.HC" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Trusna Meher" and d["authors"][-1] == "Paul Jennings"
    assert any("Warwick" in a for a in d["affiliations"])
    assert "NO public repo/code/weights" in d["license"]["repo"]
    assert "not downloaded" in d["license"]["repo"] and "Supplementary_material.xlsx" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no public repo/code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()

    mr = d["metrics_results"]
    assert "five classes" in d["method"]["pipeline"] or "five classes" in mr["five_classes"]
    assert "seven boundary rules" in d["method"]["pipeline"].lower() or "seven boundary" in mr["five_classes"]
    assert "eleven" in mr["five_classes"] and "nine" in mr["five_classes"] and "5 of 11" in mr["five_classes"]
    assert "38" in d["method"]["protocol"] and "37 in scope" in d["method"]["protocol"]
    assert "22 primary sources" in mr["inventory_table1"]
    dist = mr["distribution_Table7"]
    assert "M 5" in dist and "A 11" in dist and "C 8" in dist and "F 6" in dist and "D 6" in dist
    assert "27 validated, 9 extrapolated, 1 speculative" in dist
    assert "Rating M" in mr["applications_Table9"] and "StVFernLV" in mr["applications_Table9"]
    lim = mr["limitations"]
    assert "Six limitations" in lim or "six limitations" in lim.lower()
    assert "falsification criterion" in lim.lower() and "sixth class" in lim.lower()
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.13616v1" in source and "paper-only" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["remote_support_taxonomy"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 21 and audit["paper_tables"] == 9 and audit["paper_figures"] == 3

    print("OK: Remote Support Taxonomy paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.13616v1 (2026-12-08, 21 pages/9 tables/3 figures, cs.HC/cs.CY/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; WMG University of Warwick)")
    print("  paper-only: no public repo/code/weights (GitHub title search 0; no code URL); arXiv ancillary Supplementary_material.xlsx not downloaded; no GPU/CARLA")
    print("  taxonomy three questions (behaviour/neighbourhood/interaction protocol) over 38-situation inventory (37 in scope) -> 5 classes M/A/C/F/D, sub-classes by stated principle, 7 boundary rules, 11-relation interaction layer (9 transfers + co-activation + learning; 5/11 independently attested), paired nomenclature; Table7 M5/A11/C8/F6/D6+concurrent1=37 (27 validated/9 extrapolated/1 speculative); Table9 licence ratings M/A/C/F/D")
    print("  limitations six: sampling frame/38 non-exhaustive/least-attested A/F/D, analysts knew AVSC frame, falsification criterion not exercised, two scope exclusions (sixth class if changed), operator practice only reported/not observed, closing-date changing instruments (StVFernLV Dec2025/California Apr2026/GTR Jun2026)")
    print("  caveats qualitative taxonomy only/no code/model/experiments; human remote-support functions not onboard planner; human-factors/remote-support safety/regulation watchlist; not CARLA/S7 fixed-rig6V/S5 work-zone; 未实测")


if __name__ == "__main__":
    main()
