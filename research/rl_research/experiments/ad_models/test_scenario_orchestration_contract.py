#!/usr/bin/env python3
"""CPU-only Scenario Orchestration paper/HTML v1 contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/scenario_orchestration")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Scenario Orchestration for Closed-loop Policy Evaluation of Autonomous Driving")
    assert d["title"] == "Scenario Orchestration for Closed-loop Policy Evaluation of Autonomous Driving"
    assert d["arxiv"] == "2611.09888"
    ver = d["version"]
    assert "v1" in ver and "2026-11-06T18:58:27Z" in ver and "cs.RO" in ver
    assert "8 pages, 5 figures" in ver and "no journal ref/DOI" in ver
    assert "5 numbered figures (Fig. 1–5)/3 numbered tables (TABLE I–III)" in ver
    assert "CC BY 4.0" in ver and "no project page/code/data/weights URL" in ver
    assert d["authors"] == ["Frieda Rong", "Zhaoyue Wang", "Veer Kapadia", "Vishaka Rajani", "Aren A. Babikian", "Xujie Si", "Mahsa Golchoubian", "Raquel Urtasun", "Igor Gilitschenski"]
    aff = " ".join(d["affiliations"])
    assert "University of Toronto" in aff and "McGill University" in aff and "frieda@cs.toronto.edu" in aff
    assert "total_count 0" in d["project_page"] and "no project page" in d["project_page"].lower()
    assert "CC BY 4.0" in d["license"]["paper"] and "No public repo/LICENSE" in d["license"]["repo"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "No public repo found" in c["repo"] and "total_count 0" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "5 numbered figures/3 numbered tables" in cc
    assert "no public repo/data/weights" in cc and "no caches" in cc and "test_scenario_orchestration_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Closed-loop policy evaluation in CARLA" in pipe and "re-time an actor" in pipe and "re-route an actor" in pipe
    assert "re-assign an actor/hero role" in pipe and "min_{theta in Theta} J(theta) s.t. I(theta)=1" in pipe
    assert "three ordered scenes" in pipe and "five categories" in pipe
    assert "6 ego policies × 6 scenario families × 4 methods =144 cells" in pipe
    assert "IDM-A assertive, IDM-B basic (IDM + PID + MOBIL), IDM-C conservative" in pipe
    assert "PlanT 2.0" in pipe and "SimLingo" in pipe and "TFv6" in pipe
    assert "ProSim" in pipe and "LASER" in pipe and "OSC2Runner" in pipe
    ev = d["method"]["evaluation"]
    assert "Ours 3.0+1 on all six families" in ev
    assert "ProSim 1.0+4 / 2.0+29 / 1.0+3 / 1.0+10 / 2.5+5 / 2.5+1" in ev
    assert "LASER 2.0+1 / 2.0+3 / 2.0+3 / 2.0+2 / 3.0+1 / 2.5+1" in ev
    assert "OSC2Runner 1.0+1 / 1.0+14 / 2.0+1 / 1.0+30 / 2.0+9 / 3.0+4" in ev
    assert "Ours IDM-A 3.0+19.5" in ev and "TFv6 2.0+19.5" in ev
    assert "OSC2Runner calibrated at 0m fails" in ev and "3/3 random initializations" in ev
    assert "PlanT 2.0 is only policy that properly 'solves'" in ev
    assert "All numbers 未实测; no CARLA run." in ev
    assert "not an AD policy/planner" in d["method"]["evaluation_note"] and "未实测" in d["method"]["evaluation_note"]

    mr = d["metrics_results"]
    assert "6 ego policies" in mr["dataset"] and "144 cells" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "Scenario success rate/3: Ours 3.0+1 all six families" in mr["results"]
    assert "only Ours realizes all scenes across all six families" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "manually specified traffic behaviors" in lim
    assert "CARLA version/map/Leaderboard/OSC2Runner setup not stated" in lim
    assert "no public code/data/weights" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public repo/project page found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Root 4 metadata files only" in ca["contents"] and "no code/" in ca["contents"] and "weights/datasets" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "5 numbered figures/3 numbered tables" in tr and "no caches" in tr
    assert "Paper CC BY 4.0" in ca["license_note"] and "no public repo/LICENSE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Closed-loop scenario-execution/orchestration evaluation methodology" in comp["blockers"][0]
    assert "No public repo/code/data/weights" in comp["blockers"][1]
    assert "No S5 work-zone" in comp["blockers"][2] and "未实测" in comp["blockers"][2]
    assert "watchlist only" in comp["s7_role"].lower() and "closed-loop policy evaluation" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2611.09888v1" and audit["paper_date"] == "2026-11-06"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 5
    assert audit["paper_main_tables"] == 3 and audit["paper_supp_tables"] == 0
    assert audit["paper_main_figures"] == 5 and audit["paper_supp_figures"] == 0
    assert audit["paper_license"] == "CC BY 4.0"
    assert "8 pages, 5 figures" in audit["paper_comments"] and "5 numbered figures" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "University of Toronto" in aa and "McGill University" in aa and "frieda@cs.toronto.edu" in aa
    assert "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public repo/code/data/weights" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "CC BY 4.0" in audit["repo_license"] and "No public repo/LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "5 figures/3 tables" in lc
    assert "test_scenario_orchestration_contract.py passes" in lc
    assert "2611.09888v1" in abstract and "2611.09888v1" in source
    assert "CC BY 4.0" in abstract and "CC BY 4.0" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Scenario Orchestration paper/HTML v1 contract check (CPU only).")
    print("  arXiv 2611.09888v1 (2026-11-06, cs.RO, 8 pages/5 figures, HTML 5 numbered figures/3 numbered tables, paper CC BY 4.0; University of Toronto/McGill); no public repo/code/data/weights; snapshot root 4 metadata files only")
    print("  study (未实测): CARLA scenario orchestrator re-time/re-route/re-assign constrained optimization; scenario realization 3 scenes vs policy failure 5 categories; 6×6×4=144 cells; Table I Ours 3.0+1 all six; Table II Ours highest policy failure rate across 6 ego policies; OSC2Runner offset/budget failures; limitations manual traffic behaviors")
    print("  CPU-only audit: no code to execute; no GPU/CUDA/CARLA/data/weights; no caches; no S7 fixed-rig/S5/LEAD; watchlist only for closed-loop policy evaluation/scenario orchestration; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
