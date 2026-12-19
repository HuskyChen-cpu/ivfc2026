#!/usr/bin/env python3
"""CPU-only ClearDrive paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/cleardrive")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("ClearDrive (End-to-End Driving via Decoupled Camera-LiDAR World Modeling")
    assert d["title"] == "End-to-End Driving via Decoupled Camera-LiDAR World Modeling"
    assert d["arxiv"] == "2612.28093"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "24 pages, 6 figures, 24 tables" in ver and "no journal ref" in ver
    assert "HTML 24 tables/6 figures" in ver and "PDF not downloaded" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "Code, weights, and our 118-log benchmark will be released upon publication" in ver
    assert d["authors"] == ["Mengxu Ma"]
    assert "No affiliation printed" in " ".join(d["affiliations"]) and "Preprint. December 17, 2026." in " ".join(d["affiliations"])
    pp = d["project_page"]
    assert "No project page or code/weights/benchmark URL" in pp and "Code, weights, and our 118-log benchmark will be released upon publication" in pp
    assert "GitHub exact title search total_count 0" in pp and "2026-12-18" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public code/weights/benchmark repository or LICENSE yet" in lic
    assert "NAVSIM/nuPlan" in lic and "pdm_scorer" in lic and "TransFuser" in lic and "WoTE" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements released" in deps and "55.9M active parameters" in deps
    assert "RTX 4090 FP32" in deps and "16.95 ms" in deps and "no GPU/CUDA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public ClearDrive weights/checkpoints" in w and "will be released upon publication" in w
    assert "118-log Queue-BL benchmark" in w and "no weights in snapshot" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public ClearDrive code/weights/118-log benchmark repo or commit found" in rs
    assert "will be released upon publication" in rs and "GitHub exact title search total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc and "no ClearDrive/NAVSIM/RTX 4090/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28093v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_pages"] == 24 and audit["paper_tables"] == 24 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 24 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and "No affiliation printed" in audit["affiliations"][0]
    assert "No project page/code/benchmark URL" in audit["project_page"] and "will be released upon publication" in audit["project_page"]
    assert "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public ClearDrive code/weights/benchmark repository found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "NAVSIM/nuPlan/pdm_scorer" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt" in lc
    assert "no ClearDrive/NAVSIM/RTX 4090/GPU/CUDA/CARLA run" in lc and "no caches" in lc
    assert "2612.28093v1" in source and "2612.28093" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "t=-1.5,-1.0,-0.5,0.0s" in pipe and "256x256" in pipe and "64m x 64m" in pipe and "0.25m cell" in pipe
    assert "ResNet-34" in pipe and "64 BEV tokens" in pipe and "K=256" in pipe and "8 waypoints" in pipe and "0.5-4.0s" in pipe
    assert "2-layer Transformer cross-attention" in pipe and "0.70M" in pipe and "128x128" in pipe and "0.5m/s" in pipe
    assert "72.1% IoU / 79.2% recall" in pipe and "dM_stat/dI=0" in pipe
    assert "p_stat=0.40" in pipe and "alpha_stat=0.90" in pipe and "alpha_ttc=0.60" in pipe
    assert "5.176m x 2.297m" in pipe and "9-point" in pipe and "Delta t_ttc=0.9s" in pipe and "v_stop=0.2m/s" in pipe
    assert "0.5*ln10=1.15" in pipe and "0.78M" in pipe and "pruned" in pipe
    assert "50% clean/20% feature U(0,0.2)/30% color-patch" in pipe and "top-16 safe vs top-32 unsafe" in pipe
    assert "30 epochs" in pipe and "103,288 navtrain" in pipe and "55.86M" in pipe and "16.95ms" in pipe and "262.7 MiB" in pipe
    ev = d["method"]["evaluation"]
    assert "12,146" in ev and "69,405" in ev and "34.05%" in ev and "30.31%" in ev and "0.025%" in ev
    assert "N=2,571" in ev and "0.24%" in ev and "422" in ev and "2,000" in ev and "512,000" in ev
    assert "NAVSIM v1.1 batched pdm_scorer.py" in ev and "lines 422-428" in ev and "line 178" in ev
    assert "0.6135" in ev and "0000548db87959c2" in ev and "0.000" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "NAVSIM navtrain 103,288" in ds and "navtest 12,146" in ds and "118-log" in ds and "422" in ds
    assert "512k-trajectory" in ds and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in ds
    t1 = mr["table1_traffic_queue"]
    assert "TransFuser 58.26->29.75 (-28.51), 722->1,650" in t1
    assert "DiffusionDriveV2 39.33->25.75 (-13.58), 1,338->1,811" in t1
    assert "WoTE 70.70->33.95 (-36.75), 255->1,484" in t1
    assert "GTRS-Dense 67.74->61.76 (-5.98), 27->335" in t1
    assert "ClearDrive 82.02->82.43 (+0.41), 91->106" in t1
    assert "drops camera-LiDAR baselines 13.6-36.8 points" in t1 and "body dimming <=1.3 points" in t1
    t2 = mr["table2_obstacle_recall"]
    assert "original 83.0/76.6/69.5/63.5/58.4/54.3" in t2
    assert "dimmed 83.0/75.4/66.9/57.2/51.0/45.5" in t2 and "Delta +0.0/-1.2/-2.6/-6.3/-7.4/-8.8" in t2
    assert "4s stationary persistence diagnostic cuts dimmed collisions 250->12" in t2
    t3 = mr["table3_navtest_unfiltered"]
    assert "ClearDrive 89.68/120/85.54/82.43 (55.9M, 17.0ms, NC99.07, DAC97.46, EP83.15, TTC95.86)" in t3
    assert "WoTE 87.80/190" in t3 and "DiffusionDriveV2 90.47/205" in t3 and "GTRS-Dense 90.25/140" in t3
    assert "cuts crashes 36.8% vs WoTE" in t3 and "85.55±0.16" in t3 and "beating GTRS 82.73" in t3
    t4 = mr["table4_stress"]
    assert "ClearDrive 89.7/85.7(44.3)/87.8(27.3)/82.7(60.3)" in t4
    assert "WoTE 87.7/77.8(50)/87.2(30)/75.5(79)" in t4 and "DiffusionDriveV2 90.7/78.6(115)/89.6(31)/74.8(126)" in t4
    assert "dense fog 89.58±.11, motion blur 88.75±.49, sun glare 89.27±.18" in t4
    t5 = mr["table5_ablations"]
    assert "A0 plain 1f cross-attn 88.93/214/32.81" in t5 and "A1 1f-only LiDAR 88.45/182/55.74(-11.20)" in t5
    assert "A2 w/o camera dropout 90.07/123/83.32(+0.31)" in t5 and "A3 w/o aux occupancy 89.44/146/81.14(-0.11)" in t5
    assert "A4 w/o hard-negative 89.55/127/80.75(+0.41)" in t5 and "Base Only w/o static penalty 89.61/130/71.00(-1.60)" in t5
    assert "Full 89.68/120/82.43(+0.41)" in t5 and "WoTE+Static Branch plug-in 88.14/156/65.78(-15.89)" in t5
    assert "DDv2+Static Branch 90.77/173/68.07(-7.31)" in t5
    t6 = mr["table6_runtime_calibration"]
    assert "ClearDrive 55.9M/16.95ms/262.7MiB/AUROC.952/Brier.079/FS10.5%" in t6
    assert "ClearDrive+Occ 56.6M/20.46ms/265.7MiB/.949/.081/9.3%" in t6
    assert "WoTE 63.9M/20.90ms/994.4MiB/.929/.101/11.7%" in t6 and "GTRS 83.0M/107.76ms/884.6MiB" in t6
    t7 = mr["table7_params_training"]
    assert "ResNet-34 image encoder 21.28M" in t7 and "camera-free LiDAR static branch 0.70M" in t7
    assert "training total 56.63M; active inference 55.86M" in t7
    assert "30 epochs, batch 96" in t7 and "image LR1.5e-4, rest 3.0e-4" in t7 and "1.5-epoch warmup" in t7
    t8 = mr["table8_seeds"]
    assert "89.66±.02" in t8 and "119±5.4" in t8 and "82.32±.77" in t8 and "85.68±2.52/82.68±1.24" in t8
    ex = mr["tables11_24_extra"]
    assert "Hydra-MDP V2-99 98.87->65.34" in ex and "WorldDrive-S1 76.18->48.54" in ex and "Dusk+BL gain +17.14 to +41.22" in ex
    assert "ClearDrive 82.83 clean ->83.17 dimmed (+.34)" in ex and "44.33->85.49" in ex and "250->12" in ex
    assert "ClearDrive 68.55 PDMS/16 crashes (3.79%)" in ex and "WoTE 56.97/82 (19.43%)" in ex
    assert "ClearDrive 88.15/13 crashes" in ex and "GTRS 87.40/21" in ex
    assert "eliminates 153 of WoTE 190 crashes" in ex and "net -70 (-36.8%)" in ex and "11:1" in ex
    assert "ClearDrive 85.54/164" in ex and "persistent stop 84.60" in ex and "85.55±0.16" in ex
    assert "WoTE 87.80->88.14" in ex and "DDv2 90.47->90.77" in ex and "dimmed still -15.89/-7.31" in ex
    assert "lead departure 95.38/0/8.17m" in ex and "ego departure 94.26/0/8.43m" in ex and "persistent stop 86.11/0/0.87m" in ex
    assert "human 8.22/8.30/0.05" in ex and "118-log lead departure 88.44/7/4.55" in ex and "ego 88.59/3/5.28" in ex
    assert "persistent stop 80.02/72/1.83" in ex and "1.62%" in ex and "241/12,146 (1.984%) top-1 switches +3.49 PDMS/-10 crashes" in ex
    assert "26 frames (0.214%) -0.011 PDMS" in ex and "WoTE+Static median DeltaS_base +0.33, breach Bu 61.62%/DeltaPu 27.78%" in ex
    assert "ClearDrive median -0.22, breach 18.78%/5.28%" in ex
    lim = mr["limitations"]
    assert "Dynamic crossing interactions" in lim and "moving agents ignored by camera-free static branch" in lim
    assert "ego in motion on 119 of 120 remaining collisions, 107 hard" in lim and "turning school bus" in lim
    assert "beyond ±32m BEV grid (18 collisions)" in lim and "79.2% on navtest" in lim
    assert "severe LiDAR degradation" in lim and "offline non-reactive evaluation" in lim
    assert "no released code/weights/118-log benchmark" in lim and "no repo license" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public ClearDrive code/weights/benchmark repo found" in ca["repo_check"]
    assert "will be released upon publication" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no ClearDrive/NAVSIM/RTX4090/GPU/CUDA/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no code/weights/benchmark repo/LICENSE yet" in ln
    assert "NAVSIM/nuPlan/pdm_scorer" in ln and "118-log benchmark unreleased" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code, weights, or 118-log benchmark" in comp["blockers"][0] and "no LICENSE" in comp["blockers"][0]
    assert "4-frame LiDAR + multi-view camera + 8-d ego status" in comp["blockers"][1]
    assert "not S7 fixed-rig 6V+5 radar/LiDAR" in comp["blockers"][1] and "not CARLA0.9.16/B2D0.0.4" in comp["blockers"][1]
    assert "NAVSIM navtrain/navtest" in comp["blockers"][2] and "±32m" in comp["blockers"][2] and "offline non-reactive" in comp["blockers"][2]
    assert "NAVSIM v1.1 batched scorer coupling bugs" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: ClearDrive paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28093v1 (2026-12-17, cs.CV, comments 24 pages/6 figures/24 tables, no journal ref, HTML 24 tables/6 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 1 author Mengxu Ma, no affiliation printed, Preprint December 17 2026)")
    print("  code/weights/benchmark: no project page/repo URL; paper says Code, weights, and our 118-log benchmark will be released upon publication; GitHub exact-title search total_count 0 on 2026-12-18; snapshot 4 metadata files only (no code/, cpu_check_output.txt, commits.txt); no code/weights/data/PDF downloaded")
    print("  method: 4-frame LiDAR+multi-view camera shared-BEV planner (256x256/0.25m BEV, ResNet-34, 64 BEV tokens, K=256 anchors x8 waypoints 0.5-4.0s, 2-layer cross-attn, log-PDM); training-only 0.78M multi-step occupancy head (pruned at inference, saves 3.51ms); inference camera-free 0.70M 4-frame LiDAR static branch (128x128 stationary map, exact zero camera sensitivity, 72.1% IoU/79.2% recall navtest); one-way multiplicative scoring p_stat=.40/alpha_stat=.90/alpha_ttc=.60, 9-point 5.176x2.297m footprint, barrier 0.5ln10=1.15; camera dropout 50/20/30, hard-negative top-16 vs top-32, 30 epochs/103,288 navtrain, 55.86M active, 16.95ms/262.7MiB RTX4090")
    print("  diagnosis/results (paper HTML v1, 未实测): brake-light dimming 0.24% pixels drops camera-LiDAR baselines 13.6-36.8 points (WoTE 70.70->33.95, crashes 255->1,484; DDv2 39.33->25.75, 1,338->1,811; ClearDrive 82.02->82.43, 91->106); WoTE future recall 54.3->45.5 at 4s; Table 3 navtest ClearDrive 89.68 PDMS/120 crashes/55.9M/17.0ms (3-seed 89.66±0.02, 119±5.4 crashes) vs WoTE 87.80/190, DDv2 90.47/205, GTRS 90.25/140; unfiltered 136 logs 85.54 (85.55±0.16), 164 crashes (2.34%), Queue-BL 82.43 vs WoTE 33.95; stress Table 4 Clean/Blackout/LiDAR-50/Rain-Snow 89.7/85.7(44.3)/87.8(27.3)/82.7(60.3); Table 5 ablations A0 88.93/214/BL32.81, A1 88.45/182/55.74, A2 90.07/123/83.32, A3 89.44/146/81.14, A4 89.55/127/80.75, Base Only 89.61/130/71.00, Full 89.68/120/82.43; plug-in WoTE 88.14/156/65.78, DDv2 90.77/173/68.07; Table 6 runtime/calibration ClearDrive 55.9M/16.95ms/262.7MiB/AUROC.952/Brier.079/FS10.5% vs WoTE 63.9M/20.90ms/994.4MiB/.929/.101/11.7%; Tables 11-24 include log-macro, 422 natural unlit (68.55/16 crashes vs WoTE 56.97/82), collision decomposition 153 eliminated/net -70, departure split, moving-FP and barrier breach audits")
    print("  caveats: no public code/weights/118-log benchmark/LICENSE; NAVSIM v1.1 batched pdm_scorer.py cross-proposal coupling bugs lines 422-428/178 (max error .6135 on token 0000548db87959c2 K=256; fixed exact 0.000; single-trajectory matches official pdm_score; no local eval modified); limits dynamic crossing interactions, ego in motion on 119 of 120 remaining collisions (107 hard), obstacles beyond ±32m, static branch 79.2% recall ceiling, severe LiDAR degradation, offline non-reactive; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 camera-LiDAR decoupling/static LiDAR safety branch watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
