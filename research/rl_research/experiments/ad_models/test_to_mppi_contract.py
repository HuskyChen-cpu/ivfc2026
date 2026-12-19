#!/usr/bin/env python3
"""CPU-only TO-MPPI paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/to_mppi")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("TO-MPPI / Timestep Sampling: A Framework for Adding Explicit Time Optimisation to MPPI in Robot Motion Planning")
    assert d["title"] == "Timestep Sampling: A Framework for Adding Explicit Time Optimisation to MPPI in Robot Motion Planning"
    assert d["arxiv"] == "2612.28852"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO" in ver and "eess.SY" in ver
    assert "comments 9 pages, 8 figures" in ver and "no journal ref" in ver
    assert "HTML 3 tables/8 figures" in ver and "Tables I-III; Figures 1-8" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "will be made publicly available upon acceptance" in ver
    assert "GitHub exact-title/phrase searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Zhenyu Gao", "Yuanchang Liu", "Cunjia Liu", "Yunda Yan"]
    aff = " ".join(d["affiliations"])
    assert "Department of Computer Science, University College London" in aff
    assert "Department of Mechanical Engineering, University College London" in aff
    assert "Loughborough University" in aff and "zhenyu.gao.24@ucl.ac.uk" in aff
    assert "yunda.yan@ucl.ac.uk (corresponding)" in aff and "c.liu5@lboro.ac.uk" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "made publicly available upon acceptance" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public TO-MPPI code/weights/data repo or LICENSE found" in lic
    assert "MPPI/MPPI-P" in lic and "Gazebo/Jackal" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements/weights released" in deps and "promised upon acceptance" in deps
    assert "RTX 3070" in deps and "local host lacks GPU/CUDA/Gazebo/Jackal/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public TO-MPPI weights/models/code found" in w and "promised publicly available upon acceptance" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public TO-MPPI code/weights/data repo found" in rs
    assert "made publicly available upon acceptance" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no Gazebo/Jackal/racing/rocket/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28852v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "9 pages, 8 figures" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "eess.SY" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Loughborough" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public TO-MPPI code/weights/data repo or project page found" in audit["repo_status"]
    assert "upon acceptance" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "PyTorch" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_to_mppi_contract.py passes" in lc
    assert "2612.28852v1" in source and "2612.28852" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "TO-MPPI extends model predictive path integral (MPPI) control" in pipe
    assert "one additional continuous decision variable" in pipe
    assert "T = N Delta t" in pipe
    assert "variational inference formulation yields shared importance weights" in pipe
    assert "execution alignment" in pipe and "Delta t_min = Delta t_s/N" in pipe
    assert "MPPI-P / TO-MPPI-P" in pipe
    ev = d["method"]["evaluation"]
    assert "Three simulated case studies" in ev and "20 random seeds" in ev
    assert "autonomous racing" in ev and "13-D nonlinear 6-DoF" in ev and "Jackal robot in Gazebo" in ev
    assert "Intel Core i7-11800H" in ev and "RTX 3070" in ev

    mr = d["metrics_results"]
    assert "Autonomous racing, rocket landing" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_racing"]
    assert "MPPI 31.6±0.1 / 226.8±1.1 / 7.17±0.02 / 9.5±0.4" in t1
    assert "TO-MPPI 25.5±0.2 / 168.9±1.1 / 6.64±0.03 / 10.2±0.3" in t1
    assert "TO-MPPI-P 23.9±0.3 / 156.5±1.1 / 6.55±0.05 / 10.4±0.2" in t1
    t2 = mr["table2_rocket"]
    assert "MPPI 113.1±8.1 / 4.49±0.55 / 177.5±11.1 / 67.2±0.6" in t2
    assert "TO-MPPI 54.2±5.1 / 3.61±1.01 / 92.5±7.8 / 73.0±1.0" in t2
    assert "TO-MPPI-P 51.8±4.9 / 2.63±0.89 / 88.9±7.4 / 81.6±1.2" in t2
    t3 = mr["table3_mobile"]
    assert "MPPI 18.4±6.8 / 25.0±2.9 / 23.8±3.7 / 23.4±1.7 / 22.6±4.8, solve 22.4±0.4" in t3
    assert "TO-MPPI 12.3±0.3 / 14.7±2.5 / 14.2±3.3 / 14.8±4.1 / 14.0±3.0, solve 25.1±0.7" in t3
    assert "TO-MPPI-P 12.3±0.2 / 13.1±0.7 / 12.6±0.4 / 12.9±0.7 / 12.7±0.6, solve 26.0±0.8" in t3
    si = mr["summary_improvements"]
    assert "31.6->25.5 s (19.3%)" in si and "113.1->54.2 s (52.1%)" in si and "22.6->14.0 s (38.1%)" in si
    assert "19-52% for standard MPPI and 19-44%" in si
    lim = mr["limitations"]
    assert "simulation-only evaluation" in lim and "validation on physical robots" in lim
    assert "promised upon acceptance" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public TO-MPPI code/weights/data repo or project page found" in ca["repo_check"]
    assert "upon acceptance" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no Gazebo/Jackal/racing/rocket/RTX 3070/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no TO-MPPI code/weights LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public TO-MPPI code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Simulation-only robot motion planning" in comp["blockers"][1]
    assert "Requires PyTorch/RTX 3070/Gazebo/Jackal" in comp["blockers"][2]
    assert "No physical-robot validation" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: TO-MPPI paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28852v1 (2026-12-17, cs.RO+eess.SY, comments 9 pages/8 figures, HTML 3 tables/8 figures, paper arXiv nonexclusive-distrib 1.0; 4 authors UCL/Loughborough; no own code URL, code promised upon acceptance, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: TO-MPPI adds prediction timestep Delta t as one continuous decision variable with fixed N, joint sampling of U and Delta t, shared importance weights via variational inference, execution alignment, time penalty + optional progress cost")
    print("  results (未实测): racing 31.6->25.5 s (TO-MPPI) / 29.5->23.9 s (TO-MPPI-P); rocket 113.1->54.2 s / 93.2->51.8 s, Delta m 177.5->92.5/88.9 kg; Jackal Gazebo overall 22.6->14.0 s / 19.3->12.7 s; 19-52% standard and 19-44% progress-cost completion-time reductions; solve overhead +5-12%")
    print("  caveats: simulation-only, future physical robots, modest solve overhead, execution alignment/time penalty trade-off; no code/weights/data; S7/S5 time-optimal MPPI planner watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
