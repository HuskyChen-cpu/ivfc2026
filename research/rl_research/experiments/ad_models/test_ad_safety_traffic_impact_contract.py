#!/usr/bin/env python3
"""CPU-only AD Safety Assessment vehicle-to-traffic impact abs-only contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ad_safety_traffic_impact")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("AD Safety Assessment Vehicle-to-Traffic Impact")
    assert d["title"] == "An approach to use safety assessment results at vehicle level to determine the safety impact at traffic level"
    assert d["arxiv"] == "2612.28951"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T15:40:46Z" in ver and "eess.SY" in ver and "no comments" in ver
    assert "2026 ITS World Congress, Oct. 19-23, 2026, Gangneung, South Korea" in ver and "no DOI" in ver
    assert "no arXiv HTML (HTTP 404)" in ver and "PDF not downloaded" in ver and "CC BY 4.0" in ver
    assert d["authors"] == ["Olaf Op den Camp", "Kingsley Adjenughwure"]
    aff = " ".join(d["affiliations"])
    assert "Affiliations not printed in arXiv abs page" in aff and "masked 'view email'" in aff
    pp = d["project_page"]
    assert "No project page, code, data, weights or paper HTML URL" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "no code/, commits.txt, cpu_check_output.txt" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "No public repo/code/data/weights or LICENSE found; paper-only" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "No code/software released" in deps and "no simulator/engine/GPU/CARLA run" in deps
    assert "no datasets/weights downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints or code found" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/data/weights repo found" in rs and "total_count 0" in rs
    assert "no arXiv HTML (HTTP 404)" in rs and "snapshot 4 metadata files only" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "abs metadata/abstract audit only" in cc
    assert "no code available to execute" in cc and "no ADS/vehicle/traffic simulation" in cc
    assert "no caches" in cc

    pipe = d["method"]["pipeline"]
    assert "Methodology/approach paper (not a model)" in pipe
    assert "current ADS/automated vehicle safety assessment and type approval focuses on safety performance at vehicle or vehicle-system level" in pipe
    assert "does not consider traffic-level safety implications" in pipe
    assert "ministerial-level policy makers" in pipe and "large-scale public-road deployment" in pipe
    assert "quantitative evidence on traffic-level safety and other related impacts" in pipe
    assert "using vehicle-level safety assessment results (e.g. from the type-approval process) to determine traffic-level safety impact" in pipe
    assert "potentially large market penetration" in pipe
    assert "methodological steps" in pipe and "joint collaboration among type-approval authorities, safety experts, and policy makers" in pipe
    ev = d["method"]["evaluation"]
    assert "Abstract-only metadata" in ev and "no numerical results, case study, validation metrics, tables, or figures" in ev
    assert "no experiments or datasets available for audit" in ev and "未实测" in ev
    en = d["method"]["evaluation_note"]
    assert "AD safety assessment / type-approval-to-traffic-impact policy methodology paper" in en
    assert "not a driving policy, planner, simulation environment, CARLA/fixed-rig 6V/S5/LEAD model or teacher" in en
    assert "no code/data/weights/HTML/PDF" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "No dataset/case study/benchmark reported" in mr["dataset"]
    assert "No quantitative results, metrics, tables or figures available" in mr["results"]
    assert "vehicle-level safety assessment/type-approval results to estimate traffic-level safety and related impacts" in mr["results"]
    assert "methodological steps and future collaboration pathways" in mr["results"]
    lim = mr["limitations"]
    assert "Abs-only audit" in lim and "no arXiv HTML (HTTP 404), no PDF downloaded" in lim
    assert "no numerical validation/case study/uncertainty analysis" in lim
    assert "no code/data/weights/software" in lim and "no AD model/planner/vehicle/CARLA/fixed-rig6V/S5/LEAD" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/data/weights repo or project page" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"] and "no HTML (HTTP 404)" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no code/, commits.txt, cpu_check_output.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "abs page only" in tr and "no code available to execute" in tr
    assert "no AD/vehicle/traffic simulation or policy analysis run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    assert "Paper CC BY 4.0" in ca["license_note"] and "no public repo/LICENSE/code/weights/data" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "AD safety assessment / type-approval-to-traffic-impact policy methodology paper" in comp["blockers"][0]
    assert "not a driving policy, planner, simulation environment" in comp["blockers"][0]
    assert "No public code/data/weights/repo, no arXiv HTML (HTTP 404), no PDF downloaded" in comp["blockers"][1]
    assert "No AD model training/inference, no CARLA 0.9.15/0.9.16" in comp["blockers"][2]
    assert "Conceptual/methodological steps and collaboration pathways only" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "AD safety assessment/regulatory methodology" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.28951v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] is None and audit["paper_figures"] is None
    assert audit["paper_html_tables"] == 0 and audit["paper_html_figures"] == 0
    assert audit["paper_license"] == "CC BY 4.0"
    assert "No comments" in audit["paper_comments"] and "2026 ITS World Congress, Oct. 19-23, 2026, Gangneung, South Korea" in audit["paper_comments"]
    assert "no DOI" in audit["paper_comments"] and "no arXiv HTML (HTTP 404)" in audit["paper_comments"]
    assert "eess.SY" in audit["paper_venue"] and "2026 ITS World Congress" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    assert "Affiliations not printed in arXiv abs page" in " ".join(audit["affiliations"])
    assert "No project/code/data/weights/HTML URL" in audit["project_page"] and "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public repo/LICENSE/code/data" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Abs metadata/abstract audit only" in lc and "no arXiv HTML (HTTP 404)" in lc
    assert "no code available to execute" in lc and "no caches" in lc and "test_ad_safety_traffic_impact_contract.py passes" in lc
    assert "2612.28951v1" in abstract and "2612.28951v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "CC BY 4.0" in abstract and "CC BY 4.0" in source
    assert "snapshot 4 元数据文件" in abstract and "snapshot = 4 metadata files" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: AD Safety Assessment vehicle-to-traffic impact abs-only contract check (CPU only).")
    print("  arXiv 2612.28951v1 (2026-12-17T15:40:46Z, eess.SY, journal ref 2026 ITS World Congress Oct 19-23 2026 Gangneung South Korea, no DOI, no comments, no arXiv HTML HTTP 404, PDF not downloaded, paper CC BY 4.0; Olaf Op den Camp/Kingsley Adjenughwure; affiliations not printed; snapshot 4 metadata files only; GitHub exact-title/approach searches 0)")
    print("  scope (未实测): methodology/approach using vehicle-level safety assessment/type-approval results to determine traffic-level safety and related impacts under potentially large ADS market penetration; drives quantitative evidence for ministerial policy makers and collaboration among type-approval authorities/safety experts/policy makers; no numerical results/tables/figures/code/data")
    print("  caveats: abs-only (no HTML/PDF); no AD policy/planner/simulation/CARLA/fixed-rig6V/S5/LEAD; watchlist only for AD safety assessment/regulatory methodology; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
