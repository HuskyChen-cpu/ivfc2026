#!/usr/bin/env python3
"""CPU-only Parameter Sharing RL Roundabout paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/param_sharing_roundabout")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Parameter Sharing RL Roundabout Driving Behavior")
    assert d["title"] == "Parameter Sharing Reinforcement Learning for Modeling Multi-Agent Driving Behavior in Roundabout Scenarios"
    assert d["arxiv"] == "2612.25028"
    ver = d["version"]
    assert "v1" in ver and "2026-12-15" in ver and "cs.RO" in ver
    assert "IEEE ITSC 2021" in ver and "no journal ref/DOI on arXiv" in ver
    assert "HTML 1 table (Table I)/5 figures (Figs. 1-5)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver and "Round 236" in ver
    assert d["authors"] == [
        "Fabian Konstantinidis",
        "Moritz Sackmann",
        "Oliver De Candido",
        "Ulrich Hofmann",
        "Jörn Thielecke",
        "Wolfgang Utschick",
    ]
    aff = " ".join(d["affiliations"])
    assert "AUDI AG" in aff and "FAU Erlangen-Nürnberg" in aff and "Technical University of Munich" in aff
    assert "@CITY" in aff and "BMWi" in aff and "prints emails" in aff
    pp = d["project_page"]
    assert "No project/code/weights/data URL" in pp and "Spinning Up" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "custom kinematic-bicycle + Frenet roundabout simulation" in deps
    assert "Spinning Up" in deps and "projected apprenticeship learning weights" in deps
    assert "no CARLA/SUMO/GPU/CUDA run" in deps and "no code/data/weights downloaded" in deps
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
    assert "no custom simulator/CARLA/SUMO/Spinning Up/PyTorch/GPU/CUDA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.25028v1" and audit["paper_date"] == "2026-12-15"
    assert audit["paper_tables"] == 1 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 1 and audit["paper_html_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "ITSC 2021" in audit["paper_comments"] and "no journal ref/DOI" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "ITSC 2021 author accepted version" in audit["paper_venue"]
    assert "no journal ref/DOI on arXiv" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "AUDI AG" in aa and "FAU Erlangen-Nürnberg" in aa and "Technical University of Munich" in aa
    assert "BMWi project @CITY funding" in aa and "HTML prints emails" in aa
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (1 table/5 figures)" in lc
    assert "no custom simulator/CARLA/SUMO/Spinning Up/PyTorch/GPU/CUDA run" in lc
    assert "no caches" in lc and "test_param_sharing_roundabout_contract.py passes" in lc
    assert "2612.25028v1" in source and "2612.25028" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "arXiv nonexclusive-distrib 1.0" in abstract and "arXiv nonexclusive-distrib 1.0" in source

    pipe = d["method"]["pipeline"]
    assert "partially observable Markov game (POMG)" in pipe and "parameter sharing" in pipe
    assert "SAC (two Q-networks + policy network" in pipe and "two hidden layers and ELU" in pipe
    assert "lr_Q=1e-3" in pipe and "lr_policy=1e-4" in pipe
    assert "gamma=0.99" in pipe and "rho=0.995" in pipe and "alpha=0.2" in pipe
    assert "4x4+1=17 routes" in pipe and "Frenet frame" in pipe
    assert "13-feature local observation (Table I)" in pipe
    assert "kinematic bicycle model" in pipe
    assert "[-45°,45°]" in pipe and "[-9,9] m/s²" in pipe
    assert "projected apprenticeship learning" in pipe
    assert "omega=[0.38,-0.71,-0.21,-0.16,-1.98e-2]" in pipe
    assert "10^6 steps of dt=0.2 s" in pipe and "central replay buffer 10^5" in pipe
    assert "minibatch 250" in pipe and "after 25 steps" in pipe
    assert "n_vehicles in {15,17,19,21,23}" in pipe
    assert ">=5 m spacing and >=60 m" in pipe and "[5,12] m/s" in pipe
    ev = d["method"]["evaluation"]
    assert "1000 traffic situations initialized per density" in ev and "150 steps" in ev
    assert "above 97% in both trained and untrained roundabout settings" in ev
    assert "untrained second roundabout" in ev and "zero-mean Gaussian perturbations" in ev
    assert "higher negative collision reward made all vehicles stop" in ev
    en = d["method"]["evaluation_note"]
    assert "AD-adjacent multi-agent traffic behavior modeling" in en
    assert "custom kinematic-bicycle simulation" in en
    assert "no CARLA 0.9.15/0.9.16/B2D/fixed-rig 6V/S5/LEAD evaluation" in en
    assert "Round 236 Graph-Based MARL Roundabout" in en and "arXiv 2612.25046" in en
    assert "ITSC 2021 SAC + parameter sharing" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "Custom kinematic-bicycle roundabout simulation" in mr["dataset"]
    assert "1000 scenarios per density" in mr["dataset"] and "no CARLA/SUMO" in mr["dataset"]
    assert "未实测" in mr["dataset"]
    ts = mr["training_setup"]
    assert "omega [0.38,-0.71,-0.21,-0.16,-1.98e-2]" in ts and "13 observation features" in ts
    assert "n_vehicles {15,17,19,21,23}" in ts
    res = mr["results"]
    assert "success rates above 97%" in res and "1000 simulations" in res
    assert "higher negative collision penalty made all vehicles stop" in res and "未实测" in res
    lim = mr["limitations"]
    assert "Custom toy roundabout simulation" in lim and "no perception/sensor model" in lim
    assert "no code/weights/data" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page" in ca["repo_check"]
    assert "Spinning Up reference link" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "1 table/5 figures" in tr and "no code available to execute" in tr
    assert "no custom simulator/CARLA/SUMO/Spinning Up/PyTorch/GPU/CUDA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Multi-agent traffic-behavior research" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "No code/weights/data or LICENSE" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16" in comp["blockers"][2] and "hand-crafted 13-feature" in comp["blockers"][2]
    assert "Toy 4-arm roundabout" in comp["blockers"][3] and "2 geometries only" in comp["blockers"][3]
    assert "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "parameter-sharing SAC" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Parameter Sharing RL Roundabout paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.25028v1 (2026-12-15, cs.RO, ITSC 2021 author accepted version, HTML 1 table/5 figures (Table I; Figs. 1-5), paper arXiv nonexclusive-distrib 1.0; AUDI AG/FAU Erlangen-Nurnberg/TUM; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: POMG multi-vehicle roundabout with parameter-sharing SAC, custom kinematic-bicycle simulation, 17 routes, 13-feature Frenet local observations, steer [-45,45] deg and accel [-9,9] m/s^2, linear reward omega=[0.38,-0.71,-0.21,-0.16,-1.98e-2] via projected apprenticeship learning; 10^6 steps dt=0.2 s, replay 10^5, minibatch 250, reset <=25 steps, n_vehicles {15,17,19,21,23}")
    print("  results (未实测): >97% success on trained and unseen roundabout; trained roundabout no off-road/timeouts, collisions rise with density, acceleration noise no significant effect; unseen roundabout slightly more collisions + some timeouts; higher negative collision penalty makes all vehicles stop; exact per-cell numbers only in Figs. 4-5")
    print("  caveats: custom toy simulation without perception/sensor model or CARLA/SUMO experiments; 2 geometries; no code/weights/data; distinct from Round 236 graph PPO roundabout (arXiv 2612.25046, ITSC 2023); S7/S5 background-traffic behavior watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
