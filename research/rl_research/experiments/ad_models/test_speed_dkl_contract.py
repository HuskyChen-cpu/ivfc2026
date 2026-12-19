#!/usr/bin/env python3
"""CPU-only Speed DKL paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/speed_dkl")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Probabilistic Estimation of Vehicle Speed for Autonomous Vehicles using Deep Kernel Learning")
    assert d["title"] == "Probabilistic Estimation of Vehicle Speed for Autonomous Vehicles using Deep Kernel Learning"
    assert d["arxiv"] == "2612.28453"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.LG" in ver and "eess.SY" in ver
    assert "Author-accepted manuscript of a paper published in the 2024 12th International Conference on Control, Mechatronics and Automation (ICCMA)" in ver
    assert "no journal ref on arXiv" in ver and "HTML 2 tables/2 figures" in ver
    assert "paper arXiv nonexclusive-distrib 1.0" in ver and "10.1109/ICCMA63715.2024.10843894" in ver
    assert "Section III Proposed Work body is empty" in ver and "LaTeXML omission" in ver
    assert "GitHub exact-title searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Esa Apriaskar", "Xingyu Liu", "Amornyos Horprasert", "Lyudmila Mihaylova"]
    aff = " ".join(d["affiliations"])
    assert "University of Sheffield" in aff and "Universitas Negeri Semarang" in aff
    assert "eapriaskar1@sheffield.ac.uk" in aff and "l.s.mihaylova@sheffield.ac.uk" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "author-accepted ICCMA 2024 manuscript" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "IEEE copyright notice" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public code/weights/data repo or LICENSE found" in lic and "SUMO" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements/weights/data released" in deps and "SUMO microscopic traffic simulator" in deps
    assert "no code/weights/data downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code found" in d["weights"]["available"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public code/weights/data repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no SUMO/GP/DKL/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28453v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 2 and audit["paper_figures"] == 2
    assert audit["paper_html_tables"] == 2 and audit["paper_html_figures"] == 2
    assert "arXiv nonexclusive-distrib 1.0" in audit["paper_license"]
    assert "12024" not in audit["paper_license"]
    assert "Author-accepted manuscript" in audit["paper_comments"] and "2024 12th International Conference" in audit["paper_comments"]
    assert "cs.LG" in audit["paper_venue"] and "eess.SY" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Sheffield" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public code/weights/data repo or project page found" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "IEEE 2024 copyright" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_speed_dkl_contract.py passes" in lc
    assert "2612.28453v1" in source and "2612.28453" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Deep Kernel Learning (DKL)" in pipe and "95% confidence" in pipe
    assert "spectral mixture kernel (Q=4)" in pipe and "Lanczos/mBCG" in pipe
    assert "C=200 m" in pipe and "N=19 vehicles" in pipe and "delta=0.2 s" in pipe and "sigma=0.5" in pipe
    assert "case 1 105 s (n=525 data points)" in pipe and "case 2 600 s (n=3000 data points)" in pipe and "35 s horizon" in pipe
    assert "Section III 'Proposed Work' has heading only (empty body from LaTeXML)" in pipe
    ev = d["method"]["evaluation"]
    assert "SUMO single ring-road" in ev and "RMSE (m/s)" in ev and "no real-world" in ev.lower() or "No real-world" in ev

    mr = d["metrics_results"]
    assert "SUMO single ring-road" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_settings"]
    assert "spectral mixture Q=4" in t1 and "ring circumference C=200 m" in t1 and "N=19 vehicles" in t1
    t2 = mr["table2_results"]
    assert "n=525 (case 1) DKL RMSE 0.17 m/s vs GP 0.48 m/s" in t2
    assert "DKL training 70.86 s vs GP 66.20 s" in t2
    assert "n=3000 (case 2) DKL RMSE 0.07 m/s vs GP 0.14 m/s" in t2
    assert "DKL training 3992.02 s vs GP 3071.87 s" in t2 and "64.58% and 50%" in t2
    lim = mr["limitations"]
    assert "single ring-road SUMO simulation" in lim and "no real-world/CARLA/closed-loop validation" in lim
    assert "much longer training time" in lim and "Section III" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page found" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no SUMO/GP/DKL/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "IEEE 2024 copyright" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "SUMO single ring-road leading-vehicle speed estimation only" in comp["blockers"][1]
    assert "Requires SUMO simulation data" in comp["blockers"][2]
    assert "HTML Section III Proposed Work empty" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Speed DKL paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28453v1 (2026-12-17, cs.LG+eess.SY, ICCMA 2024 author-accepted manuscript, HTML 2 tables/2 figures, paper arXiv nonexclusive-distrib 1.0 + IEEE 2024 notice/DOI, HTML Section III empty; 4 authors Sheffield/Universitas Negeri Semarang; no code/weights/data URL, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: GP + Deep Kernel Learning probabilistic leading-vehicle speed estimation; SUMO single ring-road C=200 m/N=19/delta=0.2 s/sigma=0.5; n=525 (105 s) and n=3000 (600 s); spectral mixture Q=4/Lanczos-mBCG; 35 s horizon; exact feature/DKL architecture missing from HTML Section III")
    print("  results (未实测): Table II RMSE DKL 0.17 vs GP 0.48 m/s (n=525, -64.58%) and 0.07 vs 0.14 m/s (n=3000, -50%); training runtime DKL 70.86 vs GP 66.20 s and 3992.02 vs 3071.87 s; DKL tighter confidence bounds/lower loss")
    print("  caveats: single ring-road SUMO only, no real/CARLA/closed-loop, DKL much slower, HTML methods section empty; no code/weights/data; S7/S5 uncertainty-aware speed estimation watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
