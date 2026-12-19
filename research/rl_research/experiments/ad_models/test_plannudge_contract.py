#!/usr/bin/env python3
"""CPU-only PlanNudge paper/HTML v1/project-page/static-site repo metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/plannudge")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("PlanNudge (frozen diffusion planner + lightweight 2D speed/curvature nudge MLP")
    assert d["title"] == "Your Diffusion-Based Driving Planner Only Needs a Nudge"
    assert d["arxiv"] == "2611.29123"
    ver = d["version"]
    assert "v1" in ver and "2026-11-22" in ver and "cs.RO" in ver
    assert "Autonomous driving" in ver and "RL Post-training" in ver and "no journal ref" in ver
    assert "HTML 8 tables/18 figures" in ver and "PDF not downloaded" in ver
    assert "CC BY-NC-SA 4.0" in ver and "license None" in ver
    assert len(d["authors"]) == 8 and d["authors"][0] == "Zilin Wang" and d["authors"][-1] == "Shimon Whiteson"
    aff = " ".join(d["affiliations"])
    assert "BOLD, University of Oxford" in aff and "Nanyang Technological University" in aff
    assert "Delft University of Technology" in aff and "Motional" in aff
    assert "internship at Motional" in aff and "corresponding author" in aff and "equal supervision" in aff
    assert d["project_page"].startswith("https://zerlinwang.github.io/plannudge/") and "HTTP 200" in d["project_page"]
    assert "Code (soon)" in d["project_page"] and "zerlinwang/plannudge" in d["project_page"]
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "license None" in lic and "gh-pages" in lic and "static project site" in lic
    assert "66 commits" in lic and "28 blobs/12,524,298B" in lic and "tracker_sensitivity.py" in lic
    deps = d["license"]["deps"]
    assert "No released code" in deps and "nuPlan" in deps and "Diffusion Planner" in deps and "HDP" in deps
    assert "PlannerRFT" in deps and "NVIDIA L4" in deps and "not downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No code/weights/checkpoints released" in w and "tools/tracker_sensitivity.py" in w
    assert "one NVIDIA L4 GPU" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] == "https://github.com/zerlinwang/plannudge"
    assert d["code"]["commit"] == "93afdd6f450c9fab4ace5bbdb4e1a6558d62c120"
    rs = d["code"]["release_scope"]
    assert "gh-pages" in rs and "66 commits" in rs and "28 blobs/12,524,298B" in rs
    assert "static project site only" in rs and "no planner/training code" in rs and "snapshot 4 metadata files only" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2611.29123v1" and audit["paper_date"] == "2026-11-22"
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 18
    assert audit["paper_html_tables"] == 8 and audit["paper_html_figures"] == 18
    assert audit["paper_license"] == "CC BY-NC-SA 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("https://zerlinwang.github.io/plannudge/")
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True
    assert audit["commit"] == d["code"]["commit"] and "license None" in audit["repo_license"]
    assert "CC BY-NC-SA 4.0" in audit["repo_license"] and "nuPlan" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code/ or cpu_check_output.txt" in lc and "snapshot 4 metadata files only" in lc
    assert "not run" in lc and "no GPU/CUDA/CARLA" in lc and "no caches" in lc
    assert "2611.29123v1" in source and "2611.29123" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Diffusion Planner" in pipe and "DDIM 5" in pipe and "HDP" in pipe and "DPM-Solver++" in pipe
    assert "SimBa residual MLP" in pipe and "192" in pipe and "20x4" in pipe and "[-1,1]^2" in pipe
    assert "v_max=1.0 m/s" in pipe and "t_ramp=1.1 s" in pipe and "kappa_max=0.05 m^-1" in pipe
    assert "a_max_lat=1.5 m/s^2" in pipe and "H_kappa=15 steps" in pipe and "zero nudge returns base plan" in pipe
    assert "TD3" in pipe and "n=10" in pipe and "0.05(a^v)^2" in pipe and "0.125(a^kappa)^2" in pipe
    assert "Ornstein-Uhlenbeck" in pipe and "speed events" in pipe and "9,396 scenarios" in pipe
    assert "4,698 failures" in pipe and "4,698 matched passes" in pipe and "NVIDIA L4" in pipe
    assert "Val14" in pipe and "Test14-hard" in pipe and "Test14-random" in pipe and "NR" in pipe and "R (reactive IDM" in pipe

    mr = d["metrics_results"]
    assert "Val14 1,118" in mr["dataset"] and "Test14-hard 272" in mr["dataset"] and "Test14-random 261" in mr["dataset"]
    assert "9,396 scenarios" in mr["dataset"] and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    t1 = mr["table1_nuplan_closed_loop"]
    assert "90.00/83.22/75.74/68.93/89.99/82.70" in t1
    assert "PlannerRFT: 89.96/84.46/77.16/72.21/90.76/85.80; 40M steps" in t1
    assert "PlanNudge: 91.07±0.25 (+1.07)/85.00±0.23 (+1.78)/77.16±0.32 (+1.42)/73.44±0.63 (+4.51)/91.03±0.65 (+1.04)/86.09±0.47 (+3.39); 6.2M steps" in t1
    assert "90.09±0.16 (+0.09)" in t1 and "85.02±0.23 (+2.32)" in t1 and "PLUTO 88.89/78.11" in t1
    t2 = mr["table2_reward_shaping"]
    assert "+0.79±0.14/+1.62±0.13 vs +1.09±0.26/+1.78±0.27" in t2
    assert "collision +0.3/+0.3 vs +0.5/+0.7" in t2
    t3 = mr["table3_speed_events"]
    assert "stalls released 9% vs 29%" in t3 and "+3.25±0.34 vs +4.55±0.64" in t3
    t5 = mr["table5_other_planners_and_traffic"]
    assert "HDP our evaluation 89.74/82.18" in t5
    assert "non-reactive traffic 91.62±0.28 (+1.88)" in t5 and "4.6M steps" in t5
    assert "reactive traffic 91.61±0.28 (+1.87)" in t5 and "8.9M steps" in t5
    t6 = mr["table6_ablations"]
    assert "terminal score only +0.79±0.14/+1.62±0.13" in t6
    assert "1-step returns +0.08±0.12/+0.34±0.28" in t6
    assert "Gaussian noise +0.52±0.11/+1.11±0.15" in t6
    assert "no speed events +1.09±0.14/+2.01±0.19" in t6
    t7 = mr["table7_submetrics"]
    assert "PlanNudge 73.44±0.63 (+4.51)/90.04±0.47 (+2.02)/83.58±0.68 (+3.01)" in t7
    assert "open-loop finetune degrades collision/TTC" in t7
    t8 = mr["table8_compute"]
    assert "20.7" in t8 and "128 PFLOPs" in t8 and "40M steps 710 PFLOPs" in t8
    lim = mr["limitations"]
    assert "small bounded plan change" in lim and "two diffusion-based planners" in lim and "simulation only" in lim
    assert "Code" in lim and "Claude Code" in lim and "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub zerlinwang/plannudge" in ca["repo_check"] and "gh-pages" in ca["repo_check"]
    assert "66 commits" in ca["repo_check"] and "28 blobs/12,524,298B" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt" in ca["contents"] and "tools/tracker_sensitivity.py" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr and "no GPU/nuPlan/CARLA" in tr
    ln = ca["license_note"]
    assert "CC BY-NC-SA 4.0" in ln and "license None" in ln and "nuPlan" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No code/weights released" in comp["blockers"][0] and "nuPlan" in comp["blockers"][0]
    assert "bounded 2D speed/curvature nudge MLP" in comp["blockers"][1]
    assert "CC BY-NC-SA 4.0" in comp["blockers"][2] and "real-vehicle" in comp["blockers"][2]
    assert "nuPlan official devkit" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: PlanNudge paper/HTML v1/project-page/static-site repo metadata contract check (CPU only).")
    print("  arXiv 2611.29123v1 (2026-11-22, cs.RO, comments Autonomous driving/Trajectory Planning/Diffusion-based Planners/Reinforcement Learning/RL Post-training/Off-policy RL, no journal ref, HTML 8 tables/18 figures, PDF not downloaded, paper CC BY-NC-SA 4.0; 8 authors Zilin Wang*/Guozheng Ma/Saeed Rahmani/Jiong Yang/Antyanta Bangunharcana/Yiluan Guo†/Jakob Nicolaus Foerster‡/Shimon Whiteson‡; BOLD University of Oxford/NTU/Delft/Motional; project page https://zerlinwang.github.io/plannudge/ HTTP 200 but lists Code (soon))")
    print("  repo zerlinwang/plannudge default gh-pages commit 93afdd6f450c9fab4ace5bbdb4e1a6558d62c120 (2026-12-01T05:52:06Z; created 2026-11-21T03:37:01Z; pushed 2026-12-01T05:52:09Z; API 11,580KB; 0 stars/0 forks; license None; 1 branch gh-pages/main 404; 66 commits; 0 releases; tree 35 entries/28 blobs/12,524,298B raw; static project site only index.html/CSS/JS/media + tools/tracker_sensitivity.py 5,884B; no planner/training code/weights/checkpoints/LICENSE); snapshot 4 metadata files only, no code/ or cpu_check_output.txt")
    print("  method/results (paper HTML v1, 未实测): freeze Diffusion Planner (DDIM 5 steps/noise .1) or HDP; SimBa residual MLP nudge actor 256/critic 512, 10 REDQ critics, zero-init output; inputs pooled tokens 192+ego state 10+first 2s plan 20x4+target subset 2; bounded nudge [−1,1]^2 speed/curvature with v_max 1.0m/s/t_ramp 1.1s/kappa_max .05/m/a_lat 1.5m/s^2/H_kappa 15 steps; TD3 n=10 returns; safety penalty .05(a^v)^2+.125(a^kappa)^2; OU noise .1/1.5s; speed events; 9,396 training scenarios (4,698 failures+4,698 passes); 6 runs one L4 GPU; nuPlan Val14/Test14-hard/Test14-random NR/R")
    print("  Table 1 Val14 NR/R, Test14-hard NR/R, Test14-random NR/R: pretrained DDIM 90.00/83.22/75.74/68.93/89.99/82.70; PlannerRFT 89.96/84.46/77.16/72.21/90.76/85.80 (40M); PlanNudge 91.07±.25(+1.07)/85.00±.23(+1.78)/77.16±.32(+1.42)/73.44±.63(+4.51)/91.03±.65(+1.04)/86.09±.47(+3.39) 6.2M; open-loop finetune 90.09±.16(+.09)/84.35±.20(+1.13)/76.39±.89(+.65)/70.42±.20(+1.49)/89.95±.43(-.04)/85.02±.23(+2.32); Table 2 safety penalty vs terminal +1.09±.26/+1.78±.27 vs +0.79±.14/+1.62±.13; Table 3 speed events score +3.25±.34->+4.55±.64; Table 5 HDP 89.74/82.18/75.91/69.06/88.02/81.94, PlanNudge non-reactive 4.6M 91.62±.28... reactive 8.9M 91.61±.28...; Table 8 128 vs 710 PFLOPs (5.6x)")
    print("  caveats: bounded nudge relies on strong planner, only 2 structured-input diffusion planners, nuPlan simulation only/no on-road; code soon/static site only/license None; external nuPlan/PDM-Closed/Diffusion Planner/HDP/PlannerRFT/PLUTO/Flow Planner/DFP/DiffusionNFT not downloaded; paper CC BY-NC-SA 4.0; Claude Code used in experiments; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 diffusion-planner RL post-training watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
