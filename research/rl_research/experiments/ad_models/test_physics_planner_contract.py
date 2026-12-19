#!/usr/bin/env python3
"""CPU-only Physics-Aware Generative Trajectory Planning paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/physics_planner")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Physics-Aware Generative Trajectory Planning (physics-aware flow-matching planner")
    assert d["title"] == "Physics-Aware Generative Trajectory Planning at the Limits of Vehicle Handling"
    assert d["arxiv"] == "2612.06910"
    ver = d["version"]
    assert "v1" in ver and "2026-12-04" in ver and "cs.RO" in ver
    assert "14 pages, 6 figures, 8 tables" in ver and "Submitted to IEEE Transactions on Vehicular Technology" in ver
    assert "HTML 8 tables/6 figures" in ver and "Tables I-VIII; Figs. 1-6" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver
    assert "YouTube video https://youtu.be/Uy2wsY_yqm8" in ver
    assert "GitHub searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Seokjun Lee", "Seung-Hyun Kong"]
    aff = " ".join(d["affiliations"])
    assert "CCS Graduate School of Mobility" in aff and "KAIST" in aff and "Daejeon" in aff
    assert "seokjunlee@kaist.ac.kr" in aff and "skong@kaist.ac.kr" in aff and "corresponding" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "https://youtu.be/Uy2wsY_yqm8" in pp and "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public code/weights/data repo or LICENSE found" in lic
    assert "Assetto Corsa" in lic and "acados/HPIPM" in lic
    deps = d["license"]["deps"]
    assert "No code/weights released" in deps and "Assetto Corsa" in deps and "RTX 3090" in deps
    assert "no code/weights/data downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public weights/checkpoints or code found" in w and "YouTube video" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public code/weights/data repo found" in rs
    assert "https://youtu.be/Uy2wsY_yqm8" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no Assetto Corsa/RTX3090/GPU/CUDA/CARLA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.06910v1" and audit["paper_date"] == "2026-12-04"
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 8 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "14 pages, 6 figures, 8 tables" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "KAIST" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public code/weights/data repo or project page found" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "Assetto Corsa/BMW/acados/HPIPM" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_physics_planner_contract.py passes" in lc
    assert "2612.06910v1" in source and "2612.06910" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Physics-aware flow-matching trajectory planner" in pipe
    assert "2 s measured history" in pipe and "450 m ahead" in pipe
    assert "n=60" in pipe and "delta_t=0.1 s" in pipe
    assert "K=15 modes per channel" in pipe and "3K=45 coefficients" in pipe
    assert "mu_x,w=D_x(F_z,w/F_z0)^(lambda_x-1)" in pipe
    assert "5 barrier groups" in pipe and "recovery admissibility T_rec=1 s, epsilon_rec=1e-3" in pipe
    assert "Terminal projection: sequence of QPs" in pipe
    assert "NMPC" in pipe and "HPIPM in acados" in pipe and "20 Hz" in pipe
    assert "L_SL = L_CFM + lambda_dyn" in pipe and "reinforcement fine-tuning RFT" in pipe
    assert "550 iterations" in pipe and "5e-5 cosine" in pipe
    ev = d["method"]["evaluation"]
    assert "BMW F82 M4" in ev and "14 training racetracks" in ev and "778k contexts" in ev
    assert "Nurburgring GP (GT, 5.1 km) unseen" in ev
    assert "BMW E92 M3 street tires at Magione" in ev and "46k contexts" in ev
    assert "pbar certified output plans" in ev and "RTX 3090" in ev

    mr = d["metrics_results"]
    assert "Assetto Corsa 14 training racetracks" in mr["dataset"] and "no CARLA/public road/real vehicle" in mr["dataset"]
    assert "未实测" in mr["dataset"]
    t1 = mr["table1_open_loop"]
    assert "pbar 95.3%" in t1 and "u>1 1.6%" in t1 and "road 7.0%" in t1 and "ADE 2.39 m" in t1
    assert "unseen racetrack pbar 97.7%" in t1 and "p50 65 ms/p99 348 ms" in t1
    assert "Raw samples: 42.8%/36.9% certified" in t1 and "ADE 0.79 m" in t1
    assert "PCFM 96.9%/99.0% certified at 4,423/8,148 ms" in t1
    assert "ECI 93.9%/97.5% at 1,252/2,011 ms" in t1 and "D-Flow 94.7%/92.4% at 289/1,581 ms" in t1
    assert "Projected Diffusion 84.2%/80.1%" in t1 and "Cost Guidance 27.1%/30.3%" in t1
    t2 = mr["table2_closed_loop"]
    assert "cert 99.7% cycles" in t2 and "excursions 4.7/100 km" in t2 and "resets 0.3/100 km" in t2
    assert "unseen racetrack cert 99.9%" in t2 and "resets 0 (26 km)" in t2
    assert "p50 81 ms/p99 378 ms" in t2
    assert "speed 122.7/118.2 km/h" in t2 and "0.84 vs 0.91" in t2 and "5.4% longer" in t2
    assert "D-Flow 97.8%/93.8% certified but resets 3.5/39.1" in t2
    assert "Projected Diffusion 90.5%/91.4% certified, resets 93.5/78.8" in t2
    assert "ECI 94.3%/97.6% certified, resets 325/1,356" in t2
    t3 = mr["table3_representation"]
    assert "waypoints friction exceedance u>1 99.5%/99.8%" in t3
    assert "conventional B-spline u>1 97.0%/98.0%, raw cert 7.6%/5.5%" in t3
    assert "decorrelated B-spline u>1 15.0%/12.1%, raw cert 62.9%/56.2%" in t3
    assert "proposed PCA u>1 13.1%/9.2%, ADE 0.79/2.53 m, FDE 2.13 m" in t3
    assert "raw cert 63.9%/49.2%" in t3
    t4 = mr["table4_terminal_selection"]
    assert "proposed pbar 95.3%/97.7%, u>1 1.6%, road 7.0%, progress 209.8 m" in t4
    assert "single-sample no selection pbar 95.5%/98.4%" in t4
    assert "CBF correction 0.25 s pbar 88.3%/79.7%" in t4
    assert "Closed-loop single-sample projection SL0 resets 15.7/100 km vs proposed 0.2" in t4
    t5 = mr["table5_learning"]
    assert "SL0 cert 63.9%/49.2%, p_raw 42.8%/36.9%" in t5
    assert "SL1+RFT 80.5%/61.1%, 68.3+/-0.5/52.8+/-0.8" in t5
    assert "RFT raises raw certified samples 48.8%->68.3%" in t5
    dr = mr["drifting"]
    assert "BMW E92 M3 street tires Magione 2.5 km" in dr and "46k contexts" in dr
    assert "RFT raises certified raw samples 41.6%->63.2%" in dr
    assert "SL completes 3/10 clean laps vs SL+RFT 9/10" in dr
    assert "excursions 88->12/100 km" in dr and "7.1->4.7 deg" in dr
    lim = mr["limitations"]
    assert "No dedicated limitations section in HTML" in lim
    assert "Assetto Corsa racetracks (14 training + Nurburgring GP unseen) and Magione drifting only" in lim
    assert "discrete-waypoint certification does not exclude between-sample/short-duration force violations" in lim
    assert "recovery plans are uncertified without guarantee" in lim
    assert "no code/weights/data (only YouTube video)" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page found" in ca["repo_check"]
    assert "https://youtu.be/Uy2wsY_yqm8" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no Assetto Corsa/RTX3090/GPU/CUDA/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no public code/weights LICENSE" in ln
    assert "Assetto Corsa/BMW F82 M4/E92 M3/acados/HPIPM" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/data repo or LICENSE; only external YouTube video" in comp["blockers"][0]
    assert "Assetto Corsa racetrack racing/drifting" in comp["blockers"][1]
    assert "Requires vehicle-specific inverse dynamics/tire/road/wheel-load parameters" in comp["blockers"][2]
    assert "Discrete-waypoint certification misses between-sample/short-duration violations" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Physics-Aware Generative Trajectory Planning paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.06910v1 (2026-12-04, cs.RO, comments 14 pages/6 figures/8 tables, submitted IEEE TVT, HTML 8 tables/6 figures, paper arXiv nonexclusive-distrib 1.0; 2 authors KAIST; only YouTube video, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: physics-aware flow-matching with whitened initial-state-constrained PCA coefficients K=15/channel; differentiable inverse dynamics/load transfer/load-sensitive friction ellipses/road/power/steering barriers; recovery certification T_rec=1 s/eps=1e-3; terminal QP projection; friction-penalty SL + RFT; NMPC acados/HPIPM 20 Hz")
    print("  results (未实测): open-loop proposed pbar 95.3%/97.7% certified, u>1 1.6%/2.3%, road 7.0%/5.5%, ADE 2.39 m, p50 65 ms/p99 348 ms; raw 42.8%/36.9%, ADE 0.79 m; PCFM 96.9/99.0% at 4423/8148 ms; closed-loop cert 99.7%/99.9%, resets 0.3/0 per 100 km (1 reset/384 km train, 0/26 km unseen), p50 81 ms; D-Flow resets 3.5/39.1; waypoints u>1 99.5% vs proposed PCA 13.1%")
    print("  caveats: Assetto Corsa racetracks/drifting only, vehicle-specific parameters, discrete-waypoint certification misses between-sample/short-duration violations, recovery plans uncertified; no code/weights/data; S7/S5 physics-aware generative trajectory planning/feasibility/NMPC watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
