#!/usr/bin/env python3
"""CPU-only Multiple Shooting/PALM paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/multiple_shooting")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("PALM / Multiple Shooting for Gradient-Based Planning with World Models")
    assert d["title"] == "Multiple Shooting for Gradient-Based Planning with World Models"
    assert d["arxiv"] == "2612.27954"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO" in ver and "cs.LG" in ver
    assert "no comments" in ver and "no journal ref" in ver
    assert "HTML 9 tables/11 figures" in ver and "Tables 1-9; Figures 1-11" in ver
    assert "paper CC BY 4.0" in ver and "GitHub exact-title searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Oumayma Bounou", "Yann LeCun"]
    aff = " ".join(d["affiliations"])
    assert "NYU" in aff and "ob2184@nyu.edu" in aff and "AMI Labs" in aff and "does not print other emails" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "Appendix A.2.10" in pp and "released upon publication" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public PALM code/weights/data repo or LICENSE found" in lic
    assert "DINO-WM/DINOv2-S" in lic and "PushT" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements/weights released" in deps and "DINO-WM offline trajectories" in deps
    assert "single NVIDIA A100" in deps and "local host lacks GPU/CUDA/DINO-WM/DINOv2/PushT/PointMaze/Wall" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public PALM weights/checkpoints or code found" in w and "promised upon publication" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public PALM code/weights/data repo found" in rs and "Appendix A.2.10" in rs
    assert "will be released upon publication" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no DINO-WM/DINOv2/PushT/PointMaze/Wall/A100/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.27954v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 9 and audit["paper_figures"] == 11
    assert audit["paper_html_tables"] == 9 and audit["paper_html_figures"] == 11
    assert audit["paper_license"] == "CC BY 4.0"
    assert "No comments" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "AMI Labs" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public PALM code/weights/data repo or project page found" in audit["repo_status"]
    assert "Appendix A.2.10" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "CC BY 4.0" in audit["repo_license"] and "DINO-WM" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_multiple_shooting_contract.py passes" in lc
    assert "2612.27954v1" in source and "2612.27954" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "first-order multiple shooting planner for planning with learned latent world models" in pipe
    assert "z_{t+1}=f(z_t,u_t)" in pipe and "augmented Lagrangian" in pipe
    assert "per-timestep multipliers lambda_t and penalties rho_t" in pipe
    assert "K of Adam iterations" in pipe and "rho_init=1" in pipe and "max 800 outer iterations" in pipe
    assert "DINOv2-S (dinov2_vits14)" in pipe and "1578-d" in pipe
    assert "depth 6, 16 heads of dim 64, MLP 2048" in pipe
    assert "PushT 2 epochs, PointMaze and Wall 100 epochs" in pipe
    ev = d["method"]["evaluation"]
    assert "25 evaluation sets from Table 2" in ev
    assert "SS-Grad" in ev and "CEM and MPPI" in ev and "LatCo and GRASP" in ev
    assert "one NVIDIA A100" in ev and "bf16" in ev

    mr = d["metrics_results"]
    assert "PointMaze, Wall, PushT" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_success"]
    assert "PALM 98.6±0.3 / 85.6±0.1 / 87.9±0.8 / 60.6±0.5 / 37.6±0.3" in t1
    assert "SS-Grad 82.8±0.5 / 61.7±0.8 / 55.3±1.0 / 29.5±0.9 / 40.3±0.4" in t1
    assert "CEM 99.8±0.1 / 97.4±0.1 / 91.7±0.4 / 86.8±0.4 / 39.7±0.5" in t1
    assert "MPPI 99.3±0.1 / 96.0±0.5 / 90.2±1.0 / 96.8±0.6 / 30.4±0.2" in t1
    assert "LatCo† 99.7 / 27.2 / 63.7 / 15.9 / 28.8" in t1
    t2 = mr["table2_sets"]
    assert "Wall same side/crossing k=25,30,40,50" in t2 and "25 evaluation sets total" in t2
    f2 = mr["figure2_distance"]
    assert "Wall crossing k=50 PALM 78.1% vs SS-Grad 31.1%, GRASP 26.1%, LatCo 7.3%" in f2
    gl = mr["goal_loss"]
    assert "PointMaze 0.021 vs 0.337" in gl and "Wall 0.0095 vs 0.056" in gl and "0.024 vs 0.033" in gl
    t5 = mr["table5_ablation"]
    assert "PALM w/o multipliers 68.2±0.4 / 2.35±0.42 / 10.8±0.1" in t5
    assert "PALM w/ fixed rho 73.5±0.2 / 4.70±0.38 / 4.71±0.19" in t5
    assert "PALM full 74.1±0.1 / 2.23±0.04 / 4.65±0.11" in t5
    t6 = mr["table6_rho"]
    assert "PALM w/o multipliers fixed rho=1 50.8±0.9" in t6 and "PALM w/ fixed rho=1 32.9±1.2" in t6
    t7 = mr["table7_pusht"]
    assert "0.2 rad 25/50/100 px PALM 70.0±6.5 / 53.0±8.7 / 40.0±10.3" in t7
    t8 = mr["table8_residuals"]
    assert "Wall SR 92.1±0.1" in t8 and "Wall crossing k=50 78.1±0.7" in t8
    t9 = mr["table9_stationary"]
    assert "PALM 92.1±0.1 / 3.59±0.09 / 10.6±0.2" in t9
    eff = mr["efficiency"]
    assert "PALM reaches 70% after 8.5 s vs CEM 30.7 s and MPPI 13.7 s" in eff
    assert "50% after 14.4 s vs CEM 26.3 s and MPPI 19.7 s" in eff
    lim = mr["limitations"]
    assert "open-loop only" in lim and "2D environments" in lim and "single DINO-WM" in lim
    assert "82% on longest Wall crossing" in lim and "78.1±0.7% at k=50" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public PALM code/weights/data repo or project page found" in ca["repo_check"]
    assert "Appendix A.2.10" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no DINO-WM/DINOv2/PushT/PointMaze/Wall/A100/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no PALM code/weights LICENSE" in ln and "DINO-WM" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public PALM code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Open-loop 2D PointMaze/Wall/PushT" in comp["blockers"][1]
    assert "Requires DINO-WM offline trajectories" in comp["blockers"][2]
    assert "Open-loop only, 2D low-dimensional action spaces" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Multiple Shooting/PALM paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.27954v1 (2026-12-17, cs.RO+cs.LG, no comments, HTML 9 tables/11 figures, paper CC BY 4.0; 2 authors NYU/AMI Labs; no own code/weights/data URL, release promised upon publication, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: PALM first-order multiple shooting + augmented Lagrangian (state+action variables, per-timestep multipliers/penalties, K=5 Adam inner steps, max 800 outer); DINO-WM (DINOv2-S, 14x14x8 latent, 1578-d state, ViT predictor); PointMaze/Wall/PushT; A100 bf16")
    print("  results (未实测): Wall crossing 85.6 / PointMaze passthrough 87.9 / rest 60.6 / PushT 37.6 vs gradient baselines; Wall crossing k=50 PALM 78.1% vs max other gradient 31.1% (abstract says 82%); ablation full SR 74.1 vs w/o multipliers 68.2; efficiency 70% PointMaze passthrough 8.5 s vs CEM 30.7 s/MPPI 13.7 s")
    print("  caveats: open-loop only, 2D low-dim action spaces, single DINO-WM architecture, simulation only, abstract 82% vs 78.1% discrepancy; no code/weights/data; S7/S5 latent-world-model planning watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
