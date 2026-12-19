#!/usr/bin/env python3
"""CPU-only FlowGuide paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/flowguide")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("FlowGuide (Future Motion-Aware Attention with Hazard Anticipation")
    assert d["title"] == "FlowGuide: Future Motion-Aware Attention with Hazard Anticipation for Monocular End-to-End Driving"
    assert d["arxiv"] == "2612.27577"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16" in ver and "cs.CV primary + cs.LG + cs.RO" in ver
    assert "no comments/journal ref" in ver and "HTML 7 tables/3 figures" in ver
    assert "PDF not downloaded" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "Code will be made publicly available" in ver and "GitHub FlowGuide+driving search 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Mona Mirzaie", "Julie Stephany Berrio-Perez", "Bodo Rosenhahn"]
    aff = " ".join(d["affiliations"])
    assert "Leibniz University Hannover" in aff and "The University of Queensland" in aff and "mirzaie@tnt.uni-hannover.de" in aff
    pp = d["project_page"]
    assert "No project page or code URL" in pp and "Code will be made publicly available" in pp
    assert "GitHub FlowGuide+driving search total_count 0" in pp and "2026-12-18" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public FlowGuide code/weights repo or LICENSE found" in lic
    assert "TCP" in lic and "CARLA 0.9.10.1" in lic and "Roach" in lic and "RAFT" in lic and "LAV/Longest6" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements released" in deps and "CARLA 0.9.10.1" in deps
    assert "420K frames from 8 towns" in deps and "189K training frames from 4 towns" in deps and "44K analysis frames" in deps
    assert "Phase A trains flow branch 25 epochs" in deps and "Phase B all components 22 epochs" in deps
    assert "frozen RAFT 6 refinement iterations" in deps and "51.9ms full" in deps and "61.1M params" in deps
    assert "local host lacks GPU/CUDA/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public FlowGuide weights/checkpoints or code released" in w
    assert "TCP baseline training code/dataset/Roach expert/pretrained RAFT" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public FlowGuide code/weights repo or commit found" in rs
    assert "Code will be made publicly available" in rs and "GitHub FlowGuide+driving search total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no FlowGuide/TCP/RAFT/CARLA/RTX 3090/GPU/CUDA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.27577v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 3
    assert audit["paper_html_tables"] == 7 and audit["paper_html_figures"] == 3
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and "Leibniz University Hannover" in audit["affiliations"][0]
    assert "No project page/code URL" in audit["project_page"] and "Code will be made publicly available" in audit["project_page"]
    assert "GitHub FlowGuide+driving search total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public FlowGuide code/weights repo found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "CARLA0.9.10.1" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt" in lc
    assert "no FlowGuide/TCP/RAFT/CARLA/RTX3090/GPU/CUDA run" in lc and "no caches" in lc
    assert "2612.27577v1" in source and "2612.27577" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "monocular end-to-end driving model" in pipe and "one front camera" in pipe and "no LiDAR, no multi-camera, no LLM" in pipe
    assert "frozen RAFT (6 refinement iterations)" in pipe and "Phi_{t-3:t}" in pipe and "Phi_{t+1:t+4}" in pipe and "T=4" in pipe
    assert "ResNet-34" in pipe and "GRU" in pipe and "alpha_flow" in pipe and "multi-scale decoder" in pipe and "quarter/half/full" in pipe
    assert "hazard head" in pipe and "p_haz" in pipe and "4 frames/2s before expert starts braking" in pipe
    assert "Cut-in cue" in pipe and "c_ant=psi_cue" in pipe
    assert "theta_haz" in pipe and "default 0.5" in pipe and "cutting throttle" in pipe and "2s horizon" in pipe
    assert "L = L_base + L_flow_full + lambda_haz L_haz" in pipe and "Charbonnier" in pipe and "attention maps" in pipe
    assert "Phase A freezes planner/trains flow branch 25 epochs" in pipe and "Phase B trains all components jointly 22 epochs" in pipe
    ev = d["method"]["evaluation"]
    assert "CARLA 0.9.10.1" in ev and "LAV = 16 route configurations in unseen Towns 02 and 05" in ev
    assert "Longest6 = 36 long routes across Towns 01-06" in ev and "online CARLA Leaderboard permanently closed" in ev
    assert "reproduced TCP" in ev and "53.2±3.2 vs published 57.0±1.9" in ev
    assert "single RTX 3090" in ev and "mean over 1000 frames" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "CARLA 0.9.10.1" in ds and "420K frames from 8 towns" in ds and "189K training frames from 4 towns" in ds
    assert "44K analysis frames" in ds and "LAV 16 routes" in ds and "Longest6 36 routes" in ds
    assert "no B2D/CARLA0.9.15/0.9.16/Bench2Drive/S5/LEAD" in ds
    t1 = mr["table1_lav"]
    assert "TCP (our repro) 53.20/84.86/0.63" in t1 and "FlowGuide 68.17/88.94/0.78" in t1
    assert "Roach Expert 77.96/98.35/0.79" in t1 and "TransFuser 39.00/84.00/0.46" in t1
    assert "TransFuser++ 70.00/99.00/0.70" in t1 and "FeD 81.60/97.60/0.84" in t1
    assert "+15.0 DS (+28%)/+4.1 RC/+0.15 IS (+24%)" in t1 and "closes 60% of TCP DS gap" in t1
    t2 = mr["table2_infractions"]
    assert "FlowGuide 0.00/0.03/0.02/0.02/0.07/0.00/0.00/0.11/0.00" in t2
    assert "TCP 0.00/0.09/0.07/0.02/0.13/0.00/0.00/0.07/0.09" in t2
    assert "route timeouts rise 0.07->0.11/km" in t2
    t3 = mr["table3_longest6"]
    assert "FlowGuide 57±1/73±1/0.80±0.00" in t3 and "TCP 46±1/62±2/0.76±0.00" in t3
    assert "Roach expert 60±2/86±1/0.69±0.03" in t3 and "+11 DS (+24%)/+11 RC" in t3
    t4 = mr["table4_collisions"]
    assert "TCP Cyclist 6.3/Motorcyclist 0.7/Car 1.7/Total 8.7" in t4
    assert "FlowGuide 2.3/0.0/1.3/3.7" in t4 and "moving-actor collisions -57%" in t4 and "cyclist collisions nearly two-thirds lower" in t4
    t5 = mr["table5_ablation"]
    assert "reproduced TCP 53.2±3.2/84.9±4.9/0.63±.02" in t5 and "concat observed flows input 42.2±1.8/71.1±1.9/0.62±.01" in t5
    assert "FlowGuide planner+arbitration full 68.2±1.7/88.9±1.9/0.78±.02" in t5
    assert "observed-flow target 53.2±1.5/77.7±1.1/0.72±.03" in t5 and "TCP+image hazard head+arbitration 50.5±4.3/71.3±8.7/0.74±.05" in t5
    t6 = mr["table6_attention"]
    assert "FlowGuide flow attention Lift 1.16 [1.14,1.19], IoU 0.132, SC 0.185, GTC 0.484" in t6
    assert "TCP trajectory-guided attention Lift 1.03 [1.02,1.05], IoU 0.051, SC 0.127, GTC 0.116" in t6
    assert "2s in advance" in t6 and "~4x more traffic actors" in t6
    t7 = mr["table7_inference"]
    assert "TCP baseline 6.6ms/17.1/25.8M" in t7 and "FlowGuide learned part w/o RAFT 19.1ms/69.0/55.8M" in t7
    assert "pretrained frozen RAFT 6 iterations 32.8ms/118.5/5.3M" in t7
    assert "FlowGuide full w/ RAFT 51.9ms/187.5/61.1M" in t7 and "adds 30M params" in t7
    lim = mr["limitations"]
    assert "tested on one backbone (TCP) only" in lim and "no real-world data/on-road transfer tested" in lim
    assert "stationary actor left to image features" in lim and "frozen RAFT dominates inference cost" in lim
    assert "online CARLA Leaderboard closed" in lim and "reproduced TCP 53.2 vs published 57.0" in lim
    assert "route timeouts increase" in lim and "theta_haz=0.5 fixed on validation" in lim
    assert "CARLA 0.9.10.1 only" in lim and "no code/weights yet" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public FlowGuide code/weights repo found" in ca["repo_check"]
    assert "Code will be made publicly available" in ca["repo_check"] and "GitHub FlowGuide+driving search total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no FlowGuide/TCP/RAFT/CARLA/RTX 3090/GPU/CUDA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no FlowGuide code/weights repo or LICENSE yet" in ln
    assert "TCP code/config" in ln and "CARLA 0.9.10.1" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public FlowGuide code/weights released" in comp["blockers"][0] and "no LICENSE" in comp["blockers"][0]
    assert "Monocular 1 front-camera TCP backbone at CARLA 0.9.10.1" in comp["blockers"][1]
    assert "not S7 fixed-rig 6V+5 radar/LiDAR" in comp["blockers"][1] and "not CARLA0.9.15/0.9.16/Bench2Drive 0.0.4" in comp["blockers"][1]
    assert "CARLA 0.9.10.1" in comp["blockers"][2] and "no official pretrained TCP" in comp["blockers"][2]
    assert "51.9ms RTX3090 full with RAFT 32.8ms" in comp["blockers"][2]
    assert "stationary actors lack observed-flow cue" in comp["blockers"][3] and "route timeouts increase" in comp["blockers"][3]
    assert "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: FlowGuide paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.27577v1 (2026-12-16, cs.CV+cs.LG+cs.RO, no comments/journal ref, HTML 7 tables/3 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 3 authors Mona Mirzaie/Julie Stephany Berrio-Perez/Bodo Rosenhahn, Leibniz University Hannover/University of Queensland)")
    print("  code/weights: no project page/code URL; paper says Code will be made publicly available (no URL); GitHub FlowGuide+driving search total_count 0 on 2026-12-18; snapshot 4 metadata files only (no code/, cpu_check_output.txt, commits.txt); no code/weights/data/PDF downloaded")
    print("  method: monocular TCP backbone (1 front camera, no LiDAR/multi-camera/LLM); frozen RAFT (6 iters, 0.5s frames) observed flows Phi_{t-3:t} -> ResNet-34/temporal attention -> GRU rollout T=4 future steps/2s -> multi-scale flow-change prediction + flow-guided attention; hazard head p_haz (expert brake onset labels 4 frames before braking) + cut-in cue; inference hazard arbitration theta_haz=0.5 cuts throttle/escalates brake for 2s; L_base + L_flow_full + lambda_haz L_haz; Phase A 25 epochs flow branch, Phase B 22 epochs all; CARLA 0.9.10.1 released TCP dataset 420K frames/8 towns (189K train 4 towns, 44K analysis)")
    print("  results (paper HTML v1, 未实测): Table I LAV FlowGuide 68.17 DS/88.94 RC/0.78 IS vs reproduced TCP 53.20/84.86/0.63 (+15.0 DS/+28%, +0.15 IS/+24%, p<0.01), Roach expert 77.96/98.35/0.79; Table II infractions/km Veh .03 vs .09, Stat .02 vs .07, Stp .07 vs .13, route timeout .11 vs .07; Table III Longest6 57±1/73±1/0.80 vs TCP 46±1/62±2/0.76 (+24% DS); Table IV moving collisions 3.7 vs 8.7 (-57%, cyclist 2.3 vs 6.3, motorcyclist 0); Table V ablation concat observed flow 42.2 vs full 68.2, observed-flow target 53.2, TCP+image hazard 50.5; Table VI attention lift 1.16 [1.14,1.19]/GTC .484 vs TCP 1.03/.116; Table VII RTX3090 full 51.9ms/61.1M (RAFT 32.8ms), TCP 6.6ms/25.8M")
    print("  caveats: monocular one backbone, no real-world/multi-sensor/LLM test, stationary actors lack observed-flow cue, RAFT dominates cost, leaderboard closed/local eval, reproduced TCP 53.2 vs published 57.0, route timeouts rise, theta_haz=.5; no code/weights/License; CARLA 0.9.10.1 only, no CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD; S7/S5 future-flow attention/hazard arbitration watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
