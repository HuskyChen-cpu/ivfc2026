#!/usr/bin/env python3
"""CPU-only mixed-autonomy DKL-PPO paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/dkl_mixed_traffic")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Uncertainty-Aware Deep Kernel Gaussian Process Estimation for Proximal Policy Optimisation Control in Mixed Autonomy Traffic Systems")
    assert d["title"] == "Uncertainty-Aware Deep Kernel Gaussian Process Estimation for Proximal Policy Optimisation Control in Mixed Autonomy Traffic Systems"
    assert d["arxiv"] == "2612.28538"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.LG primary + eess.SY" in ver
    assert "Author-accepted manuscript of a paper published in the 2026 IEEE International Conference on Multisensor Fusion and Integration for Intelligent Systems (MFI)" in ver
    assert "journal ref 2026 IEEE International Conference on Multisensor Fusion and Integration for Intelligent Systems (MFI), Pilsen, Czech Republic, 2026, pp. 1-6" in ver
    assert "HTML 3 tables/4 figures" in ver and "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "10.1109/MFI71415.2026.11787729" in ver
    assert "no own code/weights/data URL" in ver and "GitHub exact-title searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Esa Apriaskar", "Xingyu Liu", "Amornyos Horprasert", "Lyudmila Mihaylova"]
    aff = " ".join(d["affiliations"])
    assert "University of Sheffield" in aff and "Universitas Negeri Semarang" in aff
    assert "eapriaskar1@sheffield.ac.uk" in aff and "l.s.mihaylova@sheffield.ac.uk" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "2026-12-19 GitHub exact-title" in pp and "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "IEEE 2026 copyright notice" in d["license"]["paper"] and "10.1109/MFI71415.2026.11787729" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "SUMO" in deps and "TraCI" in deps and "PPO" in deps and "Matérn-1/2" in deps
    assert "no SUMO/PPO/DKL/GP/GPU/CUDA/CARLA run" in deps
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
    assert "no SUMO/PPO/DKL/GP/GPU/CUDA/CARLA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28538v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 4
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 4
    assert "Author-accepted manuscript of a paper published in the 2026 IEEE International Conference on Multisensor Fusion and Integration for Intelligent Systems (MFI)" in audit["paper_comments"]
    assert "2026 IEEE International Conference on Multisensor Fusion and Integration for Intelligent Systems (MFI), Pilsen, Czech Republic, 2026, pp. 1-6" in audit["paper_venue"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["paper_license"] and "10.1109/MFI71415.2026.11787729" in audit["paper_license"]
    assert audit["authors"] == d["authors"] and "University of Sheffield" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (3 tables/4 figures)" in lc and "no SUMO/PPO/DKL/GP/GPU/CUDA/CARLA run" in lc
    assert "no caches" in lc and "test_dkl_mixed_traffic_contract.py passes" in lc
    assert "2612.28538v1" in source and "2612.28538" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "C=200 m" in pipe and "N=16 vehicles" in pipe and "Delta_t=0.5 s" in pipe
    assert "o_t=[v_AV, v_L, d]" in pipe and "[-2.5, 1.8]" in pipe
    assert "warm-up T_init=500 s" in pipe and "fixed horizon T=1000 s" in pipe and "r=v_AV" in pipe
    assert "critic MLP with two 64-unit Tanh" in pipe
    assert "H in {48,72,96} steps = 24/36/48 s" in pipe and "1440 missing lead-velocity states" in pipe
    assert "first five PPO training episodes" in pipe
    assert "256-128-8" in pipe and "Matérn-1/2 ARD" in pipe and "[-1,1]^8" in pipe
    assert "95th percentile" in pipe and "10 particles" in pipe and "N_le=10" in pipe
    ev = d["method"]["evaluation"]
    assert "episodes 6-10" in ev and "50 Monte Carlo runs" in ev
    assert "8,738.71 s" in ev and "10,291.24 s" in ev and "No separate limitations section" in ev
    en = d["method"]["evaluation_note"]
    assert "Distinct paper from Speed DKL" in en and "2612.28453" in en and "N=19" in en

    mr = d["metrics_results"]
    assert "SUMO single-lane ring road C=200 m, N=16 vehicles, Delta_t=0.5 s" in mr["dataset"]
    assert "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_rmse"]
    assert "0.0788±0.0009 vs 0.1311±0.0010" in t1
    assert "0.0994±0.0009 vs 0.1500±0.0014" in t1
    assert "0.0873±0.0009 vs 0.2018±0.0013" in t1
    assert "0.0760±0.0017 vs 0.2645±0.0017" in t1
    assert "0.0931±0.0010 vs 0.1352±0.0013" in t1
    t2 = mr["table2_reward"]
    assert "No Missing 16062.67 / 16210.39" in t2
    assert "PPO-DKL 24 s 15774.53 / 15948.79, 36 s 15794.80 / 15958.91, 48 s 15810.39 / 15971.26" in t2
    assert "approximately 98%" in t2
    assert "PPO-GP 24 s 15167.42 / 15383.18" in t2 and "Linear extrapolation 24 s 15512.13 / 15665.04" in t2
    t3 = mr["table3_speed"]
    assert "No Missing 8.4760±0" in t3
    assert "PPO-DKL 24 s 8.3059±0.0003, 36 s 8.3109±0.0002, 48 s 8.3142±0.0002" in t3
    assert "PPO-GP 24 s 8.0194±0.0010" in t3
    figs = mr["figures"]
    assert "Fig. 1" in figs and "Fig. 4" in figs and "36 s burst" in figs
    lim = mr["limitations"]
    assert "No separate Limitations section" in lim and "single-lane SUMO ring road" in lim
    assert "only leader velocity is missing" in lim and "not numerically stated" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "3 tables/4 figures" in tr and "no code available to execute" in tr
    assert "no SUMO/PPO/DKL/GP/GPU/CUDA/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "IEEE 2026 copyright notice" in ln and "10.1109/MFI71415.2026.11787729" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Mixed-autonomy longitudinal control research" in comp["blockers"][0]
    assert "Requires SUMO/TraCI" in comp["blockers"][1]
    assert "Only leader-vehicle speed is missing" in comp["blockers"][2]
    assert "No public code/weights/checkpoints or LICENSE found" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Uncertainty-Aware Deep Kernel GP for PPO in Mixed Autonomy Traffic paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.28538v1 (2026-12-17, 2026 IEEE MFI author-accepted manuscript, cs.LG+eess.SY, HTML 3 tables/4 figures (Tables I-III; Figures 1-4), paper arXiv nonexclusive-distrib 1.0 + IEEE 2026 notice/DOI 10.1109/MFI71415.2026.11787729; Esa Apriaskar/Xingyu Liu/Amornyos Horprasert/Lyudmila Mihaylova, University of Sheffield EEE + Universitas Negeri Semarang; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: SUMO single-lane ring road C=200m N=16 Delta_t=0.5s; PPO Gaussian actor + 2x64 Tanh critic, GAE gamma=.99 lambda=.95, clip .2; 3-D observation [v_AV,v_L,d], continuous acceleration clipped [-2.5,1.8], warm-up 500s + horizon 1000s, reward v_AV; leader velocity missing in bursts H={48,72,96} steps = 24/36/48s (1440 missing states/episode), first 5 episodes clean; DKL MLP LN/256/128/8/Tanh -> [-1,1]^8 + Matérn-1/2 ARD GP trained by exact MLL; uncertainty-gated mean vs 10-particle sampling at 95th percentile")
    print("  results (未实测): Table I RMSE ep6-10 DKL 0.0788/0.0994/0.0873/0.0760/0.0931 vs GP 0.1311/0.1500/0.2018/0.2645/0.1352 m/s; Table II cumulative reward No Missing 16062.67 (mean last 20 16210.39), PPO-DKL 15774.53/15794.80/15810.39 (mean last 20 15948.79/15958.91/15971.26) for 24/36/48s bursts, PPO-GP 15167.42/15202.55/15289.25, linear 15512.13/15021.80/14278.05, no pred 14292.02/14296.68/14270.89; ~98% retention; Table III avg AV speed No Missing 8.4760 vs PPO-DKL 8.3059/8.3109/8.3142, PPO-GP 8.0194/8.0556/8.0985; DKL train 8,738.71s vs GP 10,291.24s")
    print("  caveats: no public code/weights/data; single-lane SUMO only, 3-D observation, only leader speed missing fixed bursts, first 5 episodes clean, window W not numerically stated, no hardware/real data/safety metrics/CARLA; distinct from Speed DKL (arXiv 2612.28453, ICCMA 2024, Round 282); S7/S5 missing-observation imputation/uncertainty-gated PPO watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
