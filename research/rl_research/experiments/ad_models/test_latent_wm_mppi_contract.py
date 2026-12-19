#!/usr/bin/env python3
"""CPU-only Sampling-based MPC over Latent World Models paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/latent_wm_mppi")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("WM-MPPI / Sampling-based Model Predictive Control over Latent World Models")
    assert d["title"] == "Sampling-based Model Predictive Control over Latent World Models for Interaction-Aware Planning"
    assert d["arxiv"] == "2612.26579"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16" in ver and "cs.RO" in ver
    assert "no comments/journal ref" in ver
    assert "HTML 0 tables/9 figures (Figs. 1-9)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "submitted to IEEE for possible publication" in ver
    assert "total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Andrei-Carlo Papuc", "Diego Martinez-Baselga", "Javier Alonso-Mora"]
    aff = " ".join(d["affiliations"])
    assert "Delft University of Technology" in aff and "University of Zaragoza" in aff
    assert "Office of Naval Research Global Grant N62909-25-12027" in aff and "Project SECURE" in aff
    assert "{a.c.papuc, j.alonsomora}@tudelft.nl" in aff and "{diegomartinez}@unizar.es" in aff
    pp = d["project_page"]
    assert "No project/code/weights/data URL" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "mjlab mobile-manipulator + box simulation" in deps and "LeWorldModel [32]" in deps
    assert "SIGReg/LeJEPA [33]" in deps and "d3rlpy [36]" in deps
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
    assert "no mjlab/LeWorldModel/MPPI/d3rlpy/CARLA/PyTorch/GPU/CUDA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.26579v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 0 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 0 and audit["paper_html_figures"] == 9
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "No comments field" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "submitted to IEEE for possible publication" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Delft University of Technology" in aa and "University of Zaragoza" in aa
    assert "ONR Global Grant N62909-25-12027 (Project SECURE)" in aa
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (0 tables/9 figures)" in lc
    assert "no mjlab/LeWorldModel/MPPI/d3rlpy/CARLA/PyTorch/GPU/CUDA run" in lc
    assert "no caches" in lc and "test_latent_wm_mppi_contract.py passes" in lc
    assert "2612.26579v1" in source and "2612.26579" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "arXiv nonexclusive-distrib 1.0" in abstract and "arXiv nonexclusive-distrib 1.0" in source

    pipe = d["method"]["pipeline"]
    assert "shared observation MLP encoder" in pipe and "32-dim" in pipe
    assert "causal transformer" in pipe and "adaptive layer normalization" in pipe
    assert "T steps with sliding window H" in pipe and "without decoding/re-encoding" in pipe
    assert "15-dim physical vector" in pipe and "not full encoder input" in pipe
    assert "LeWorldModel/SIGReg/LeJEPA" in pipe and "lambda_SIG*L_SIG" in pipe and "lambda_dec*L_dec" in pipe
    assert "Halton->Gaussian perturbations" in pipe and "biased weighting [6]" in pipe
    assert "no-input-actions ancillary controller" in pipe
    assert "0.5 u_x,0.5 u_y,u_psi" in pipe and "q+0.05 u_q" in pipe
    assert "H=5 context frames, T=4 prediction steps" in pipe and "0.4 s" in pipe
    assert "w_c=100" in pipe and "0.05 m" in pipe and "+/-30°" in pipe and "0.06 m" in pipe
    assert "free 2 kg box 0.7x0.7x0.5 m" in pipe and "mjlab [35]" in pipe
    ev = d["method"]["evaluation"]
    assert "5,056 episodes each (15,168 total, ~21 h combined experience, 5 s/episode, 64 parallel envs, success termination disabled)" in ev
    assert "100 matched episode seeds per task and 3 independent training initializations" in ev
    assert "10 s timeout" in ev and "separating-axis base-box clearance with d_c=0.05 m" in ev
    assert "IQL and TD3+BC via d3rlpy" in ev and "4 hindsight-relabeled copies per episode" in ev
    assert "without analytic collision rollouts or execution guard" in ev
    assert "highest observed success on Reach-Goal and Reach-Goal-Clearance" in ev
    assert "slightly lower than IQL but mean final box distance to goal almost half" in ev
    assert "numeric success values not printed in text" in ev
    en = d["method"]["evaluation_note"]
    assert "Robot mobile-manipulation latent world-model/MPPI research" in en
    assert "not AD/autonomous-driving or CARLA policy/planner" in en
    assert "no CARLA 0.9.15/0.9.16/B2D/fixed-rig 6V/S5/LEAD" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "Custom mjlab mobile-manipulator + 2 kg box" in mr["dataset"]
    assert "15,168 offline episodes" in mr["dataset"] and "3 tasks x 100 matched seeds x 3 seeds" in mr["dataset"]
    assert "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    arch = mr["architecture"]
    assert "32-dim encoder input" in arch and "15-dim decoder" in arch
    assert "SIGReg latent loss" in arch and "LeWorldModel" in arch
    assert "hidden dims/Z/K/R/lambda not printed in HTML text" in arch
    res = mr["results"]
    assert "higher observed success than IQL and TD3+BC" in res
    assert "Reach-Goal and Reach-Goal-Clearance" in res and "Push-Box success slightly lower than IQL" in res
    assert "Figures 3-5 only" in res and "未实测" in res
    lim = mr["limitations"]
    assert "Simulation-only mobile manipulation" in lim
    assert "depends on interaction-data coverage and rollout accuracy" in lim
    assert "no code/weights/data" in lim and "no CARLA/AD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "0 tables/9 figures" in tr and "no code available to execute" in tr
    assert "no mjlab/LeWorldModel/MPPI/d3rlpy/CARLA/PyTorch/GPU/CUDA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Robot mobile-manipulation latent world model" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "Requires custom mjlab mobile-manipulator" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16" in comp["blockers"][2] and "6-joint arm offsets" in comp["blockers"][2]
    assert "Planar mobile manipulator with 2 kg box only" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "latent world-model planning ideas" in comp["s7_role"]
    assert "H=5,T=4" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Sampling-based MPC over Latent World Models paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.26579v1 (2026-12-16, cs.RO, no comments/journal ref, HTML 0 tables/9 figures (Figs. 1-9), paper arXiv nonexclusive-distrib 1.0; TU Delft/University of Zaragoza; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: offline latent world model (32-dim state -> latent; causal transformer predictor with AdaLN action conditioning, H=5/T=4 sliding-window autoregressive rollout without decode/re-encode; jointly trained MLP decoder outputs 15-dim task-relevant physical vector; LeWorldModel/SIGReg/LeJEPA objective with multistep rollout supervision) + MPPI receding-horizon planning (Halton perturbations, biased weighting + no-input ancillary controller, frozen world model; tasks changed via planning cost)")
    print("  evaluation (未实测): mjlab mobile manipulator (planar base + 6-joint arm) + 2 kg box; kinematic MPPI expert collects 3x5,056=15,168 episodes (~21 h; 64 parallel envs; 5 s each at delta=0.1 s); Reach-Goal/Reach-Goal-Clearance/Push-Box x 100 matched seeds x 3 training seeds, 10 s timeout; baselines IQL/TD3+BC via d3rlpy; WM-MPPI highest observed success on Reach-Goal and Reach-Goal-Clearance, Push-Box success slightly lower than IQL but mean final box distance nearly half; numeric values only in Figures 3-5")
    print("  caveats: simulation-only mobile manipulation; depends on data coverage/rollout accuracy; K/R/lambda/hidden sizes not printed; no code/weights/data; no CARLA/AD/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD; S7/S5 latent world-model/MPPI planning watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
