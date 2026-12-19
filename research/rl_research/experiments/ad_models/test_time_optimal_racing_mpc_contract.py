#!/usr/bin/env python3
"""CPU-only Time-Optimal Autonomous Racing MPC paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/time_optimal_racing_mpc")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Time-Optimal Autonomous Racing MPC")
    assert d["title"] == "Time-Optimal Autonomous Racing using Economic and Tuned-Tracking Model Predictive Control"
    assert d["arxiv"] == "2612.28455"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "eess.SY primary + cs.RO" in ver
    assert "8 pages, 5 figures, 1 table" in ver and "IEEE Robotics and Automation Letters" in ver
    assert "no journal ref/DOI" in ver and "4 numbered figures" in ver and "Fig. 2 has 3 panels" in ver
    assert "1 table (Table I)" in ver and "CC BY 4.0" in ver and "total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == [
        "Matteo Facchino",
        "Christian Friedrich",
        "Amon Lahr",
        "Melanie N. Zeilinger",
        "Mario Zanon",
        "Andrea Carron",
    ]
    aff = " ".join(d["affiliations"])
    assert "IMT School for Advanced Studies Lucca" in aff and "ETH Zurich" in aff
    assert "NCCR Automation" in aff and "51NF40_225155" in aff and "Swiss National Science Foundation" in aff
    assert "HTML prints emails" in aff
    pp = d["project_page"]
    assert "No project/code/weights/data URL" in pp and "accompanying video" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "CasADi (P=120)" in deps and "acados SQP-RTI (N=40, 3 consecutive SQP-RTI steps per update)" in deps
    assert "Pacejka" in deps and "CRS simulation framework" in deps and "motion-capture" in deps
    assert "no CARLA/GPU/CUDA run" in deps and "no code/data/weights downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code found" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False
    assert c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/weights/data repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "no code available to run" in cc
    assert "no CRS/CasADi/acados/motion-capture/CARLA/PyTorch/GPU/CUDA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28455v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 1 and audit["paper_figures"] == 4
    assert audit["paper_html_tables"] == 1 and audit["paper_html_figures"] == 4
    assert audit["paper_license"] == "CC BY 4.0"
    assert "8 pages, 5 figures, 1 table" in audit["paper_comments"]
    assert "Submitted to IEEE Robotics and Automation Letters" in audit["paper_comments"]
    assert "no journal ref/DOI" in audit["paper_comments"]
    assert "eess.SY primary + cs.RO" in audit["paper_venue"] and "no journal ref/DOI" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "IMT School for Advanced Studies Lucca" in aa and "ETH Zurich" in aa
    assert "NCCR Automation" in aa and "51NF40_225155" in aa and "HTML prints emails" in aa
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (1 table/4 numbered figures)" in lc
    assert "no CRS/CasADi/acados/motion-capture/CARLA/PyTorch/GPU/CUDA run" in lc
    assert "no caches" in lc and "test_time_optimal_racing_mpc_contract.py passes" in lc
    assert "2612.28455v1" in source and "2612.28455" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "CC BY 4.0" in abstract and "CC BY 4.0" in source

    pipe = d["method"]["pipeline"]
    assert "periodic time-optimal control problem (PTOCP)" in pipe and "P=120" in pipe
    assert "T_j in [25,50] ms" in pipe and "dynamic bicycle model with Pacejka" in pipe
    assert "z=[X,Y,psi,vx,vy,omega,tau,delta]" in pipe and "u=[u_tau,u_delta]" in pipe
    assert "sum(T_j + gamma*(u_tau,j^2 + u_delta,j^2))" in pipe
    assert "periodic economic MPC (EMPC)" in pipe and "quadratic tracking MPC (TMPC)" in pipe
    assert "locally first-order equivalent to EMPC around the PTOO" in pipe
    assert "MPCC baseline" in pipe and "T_s=33 ms" in pipe
    assert "acados SQP-RTI" in pipe and "prediction horizon N=40" in pipe and "~9 ms per MPC update" in pipe
    ev = d["method"]["evaluation"]
    assert "CRS framework" in ev and "gamma=1e-3" in ev
    assert "First-lap times: EMPC 4.293 s, TMPC 4.467 s, MPCC 4.527 s" in ev
    assert "second-lap times: EMPC 4.020 s, TMPC 4.020 s, MPCC 4.336 s" in ev
    assert "gamma=1e-2" in ev and "4.311 s" in ev and "50 consecutive laps per controller" in ev
    assert "EMPC achieves lowest average lap time" in ev and "TMPC remains competitive" in ev
    assert "MPCC largest lap-time variability" in ev and "~9 ms optimization per MPC update" in ev
    assert "only in Fig. 4" in ev
    en = d["method"]["evaluation_note"]
    assert "Autonomous racing/vehicle-control research" in en and "miniature race car" in en
    assert "not a full-size autonomous-driving policy, planner or CARLA/fixed-rig 6V/S5/LEAD" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "CRS simulation + miniature autonomous racing hardware platform" in mr["dataset"]
    assert "50 consecutive hardware laps per controller" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_ptoo"]
    assert "gamma=0 -> 3.941 s" in t1 and "gamma=1e-3 -> 4.001 s" in t1 and "gamma=1e-2 -> 4.311 s" in t1
    assert "P=120 stages" in t1 and "T_min=25 ms" in t1 and "T_max=50 ms" in t1
    sr = mr["simulation_results"]
    assert "first lap EMPC 4.293 s / TMPC 4.467 s / MPCC 4.527 s" in sr
    assert "second lap EMPC 4.020 s / TMPC 4.020 s / MPCC 4.336 s" in sr
    hr = mr["hardware_results"]
    assert "50 consecutive laps per controller" in hr and "EMPC lowest average lap time" in hr
    assert "largest lap-time variability" in hr and "~9 ms optimization per MPC update" in hr
    assert "exact averages only in Fig. 4" in hr
    lim = mr["limitations"]
    assert "Autonomous racing on a known fixed track with single miniature vehicle" in lim
    assert "no perception, traffic, CARLA, Bench2Drive, fixed-rig 6V or S5/LEAD" in lim
    assert "no code/weights/data" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "1 table/4 numbered figures" in tr and "comments say 8 pages/5 figures/1 table" in tr
    assert "no code available to execute" in tr
    assert "no CRS/CasADi/acados/motion-capture/CARLA/PyTorch/GPU/CUDA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Autonomous-racing MPC research" in comp["blockers"][0] and "not a driving policy" in comp["blockers"][0]
    assert "Requires dynamic bicycle/Pacejka vehicle model" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16, Bench2Drive, fixed-rig 6V or S5 work-zone evaluation" in comp["blockers"][2]
    assert "single vehicle on known fixed track without perception/traffic" in comp["blockers"][2]
    assert "Hardware exact lap-time averages only in Fig. 4" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "periodic time-optimal orbit" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Time-Optimal Autonomous Racing MPC paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.28455v1 (2026-12-17, eess.SY+cs.RO, comments 8 pages/5 figures/1 table, submitted IEEE RA-L, HTML 1 table/4 numbered figures (Fig. 2 has 3 panels), paper CC BY 4.0; IMT Lucca/ETH Zurich; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: dynamic bicycle/Pacejka; offline periodic time-optimal control problem PTOCP (P=120, T_j in [25,50] ms, CasADi) -> PTOO lap times gamma=0 3.941 s / 1e-3 4.001 s / 1e-2 4.311 s; periodic EMPC + offline primal-dual tuned tracking MPC (locally first-order equivalent to EMPC) vs manually tuned MPCC (T_s=33 ms); acados SQP-RTI N=40, 3 SQP-RTI steps/update, ~9 ms/update")
    print("  results (未实测): CRS simulation first lap EMPC 4.293 / TMPC 4.467 / MPCC 4.527 s, second lap EMPC/TMPC 4.020 s vs MPCC 4.336 s; hardware miniature race car + motion capture, 50 consecutive laps/controller, all lap times > PTOO 4.311 s, EMPC lowest average lap time, TMPC competitive/comparable variability, MPCC largest variability + manual tuning; exact hardware averages only in Fig. 4")
    print("  caveats: single miniature race car on known fixed track, no perception/traffic/CARLA; no code/weights/data; S7/S5 control/planning reference watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
