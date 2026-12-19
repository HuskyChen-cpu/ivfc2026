#!/usr/bin/env python3
"""CPU-only SeaRaV maritime radar-vision benchmark paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/searav_radar_vision")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("SeaRaV: A Maritime Radar–Vision Benchmark and a Radar-Centric Fusion Framework for Vessel Detection")
    assert d["title"] == "SeaRaV: A Maritime Radar–Vision Benchmark and a Radar-Centric Fusion Framework for Vessel Detection"
    assert d["arxiv"] == "2612.28132"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "10 pages, 5 figures, 4 tables" in ver and "no journal ref" in ver
    assert "HTML 4 tables/5 figures (Tables 1-4; Figures 1-5)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Kun Zuo", "Shihong Liu", "Ziao Li", "Tingxuan Gu", "Chenqiang Gao"]
    aff = " ".join(d["affiliations"])
    assert "School of Intelligent Systems Engineering, Sun Yat-sen University" in aff
    assert "no author emails" in aff and "OpenAI ChatGPT/Codex" in aff
    pp = d["project_page"]
    assert "No own project/code/dataset/weights URL" in pp
    assert "will be made publicly available" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public dataset/code/weights repo or LICENSE released yet" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "MMUSV-Sim (Unreal Engine 5 + Microsoft Project AirSim)" in deps
    assert "one simulated 360-degree ray-based radar + four cameras at 6 m height" in deps
    assert "WHUT-MSFVessel/Pohang Canal" in deps and "no GPU/CUDA/Unreal/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code/dataset found" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False
    assert c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/weights/dataset repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "no code available to run" in cc
    assert "no MMUSV-Sim/Unreal/Project AirSim/PPI dataset/WHUT-MSFVessel/Pohang Canal/RT-DETR/YOLO/DINO/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28132v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "10 pages, 5 figures, 4 tables" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Sun Yat-sen University" in aa and "no author emails" in aa and "OpenAI ChatGPT/Codex" in aa
    assert "No project page or own code/dataset/weights URL" in audit["project_page"]
    assert "will be made publicly available" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public dataset/code/weights repo or LICENSE" in audit["repo_license"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (4 tables/5 figures)" in lc
    assert "no MMUSV-Sim/Unreal/Project AirSim/dataset/RT-DETR/YOLO/DINO/GPU/CUDA/CARLA run" in lc
    assert "no caches" in lc and "test_searav_radar_vision_contract.py passes" in lc
    assert "2612.28132v1" in source and "2612.28132" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "arXiv nonexclusive-distrib 1.0" in abstract and "arXiv nonexclusive-distrib 1.0" in source

    pipe = d["method"]["pipeline"]
    assert "MMUSV-Sim (maritime simulation platform on Unreal Engine 5 + Microsoft Project AirSim)" in pipe
    assert "three maritime scenes" in pipe and "22 vessel models" in pipe and "four times of day" in pipe
    assert "five weather conditions" in pipe and "one simulated ray-based 360-degree radar and four cameras mounted at 6 m" in pipe and "1 Hz" in pipe
    assert "five observation-level radar degradation simulations" in pipe and "patchy sea clutter" in pipe
    assert "22,744 synchronized samples" in pipe and "90,976 PPI records" in pipe and "151,854 object-level radar-vision correspondences" in pipe
    assert "77.4% radar annotations and 64.8% vision annotations" in pipe and "N=300 shared radar queries" in pipe
    assert "deformable attention" in pipe and "Hungarian algorithm" in pipe
    ev = d["method"]["evaluation"]
    assert "YOLO (Ultralytics YOLO11), RT-DETR, DINO" in ev
    assert "DinoRADE, RaCFormer, RCBEVDet, M2D-LIF" in ev and "Achelous++, ASY-VRNet" in ev
    assert "Ours PPI AP_0.5 89.18, AP_75 75.38, mAP 64.89, R@0.5 96.00, P_D 82.21" in ev
    assert "visible AP_0.5 78.32, AP_75 48.24, mAP 46.01, R@0.5 88.37; association mAP_rel 75.11" in ev
    assert "RCBEVDet PPI 76.07/61.28/57.12/87.86/61.42" in ev
    assert "DINO PPI 73.90/56.67/48.92/93.86/54.78" in ev
    assert "~40-point gap between R@0.5 and P_D" in ev
    assert "radar-only mAP 47.50 / P_D 51.62" in ev and "unguided fusion 45.71 / 49.76 / association 58.25" in ev
    assert "independent queries 61.58 / 77.82 / 60.24" in ev and "full model 64.89 / 82.21 / 75.11" in ev
    assert "WHUT None radar mAP 55.62, vision AP_0.5 93.54, association 92.31" in ev
    assert "Noise-augmented 80.84/100.00/100.00" in ev and "Pohang None 16.87/71.81/54.29" in ev
    assert "Noise-augmented 61.15/96.01/86.13" in ev and "raises radar mAP by 25.22 and 44.28 points" in ev
    en = d["method"]["evaluation_note"]
    assert "Synthetic shipborne maritime radar-vision benchmark" in en
    assert "not an autonomous-driving road policy/planner or CARLA/fixed-rig 6V/S5/LEAD model" in en
    assert "CARLA is not used" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "SeaRaV synthetic maritime radar-vision benchmark" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    assert "22,744 object-level paired samples" in mr["table1_datasets"] and "PoLaRIS 295" in mr["table1_datasets"]
    t2 = mr["table2_benchmark"]
    assert "Ours PPI AP_0.5 89.18, AP_75 75.38, mAP 64.89, R@0.5 96.00, P_D 82.21" in t2
    assert "visible AP_0.5 78.32, AP_75 48.24, mAP 46.01, R@0.5 88.37; association mAP_rel 75.11" in t2
    assert "DINO PPI 73.90/56.67/48.92/93.86/54.78" in t2 and "association 42.13" in t2
    assert "RT-DETR PPI 70.63/56.12/48.45/92.05/50.43" in t2 and "association 42.24" in t2
    assert "YOLO PPI 62.33/50.99/43.83/85.14/44.90" in t2 and "association 30.89" in t2
    t3 = mr["table3_ablation"]
    assert "radar-only 47.50/51.62/–" in t3 and "unguided fusion 45.71/49.76/58.25" in t3
    assert "independent queries 61.58/77.82/60.24" in t3 and "full model 64.89/82.21/75.11" in t3
    t4 = mr["table4_real_adaptation"]
    assert "WHUT-MSFVessel None 55.62/93.54/92.31, Original-only 74.84/100.00/100.00, Noise-augmented 80.84/100.00/100.00" in t4
    assert "Pohang Canal None 16.87/71.81/54.29, Original-only 56.61/77.35/64.11, Noise-augmented 61.15/96.01/86.13" in t4
    assert "+25.22 and +44.28 radar mAP points" in t4
    lim = mr["limitations"]
    assert "Synthetic shipborne maritime scenes" in lim and "only promised to be publicly available later" in lim
    assert "no explicit Limitations section" in lim and "no planning/control/CARLA/road AD" in lim
    assert "no CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/dataset/weights repo or project page" in ca["repo_check"]
    assert "promised later without URL" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 tables/5 figures" in tr and "no code available to execute" in tr
    assert "no MMUSV-Sim/Unreal/Project AirSim/dataset/RT-DETR/YOLO/DINO/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no dataset/code/weights repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Synthetic shipborne maritime radar-vision benchmark and vessel-detection fusion research" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "Dataset/code/weights not released" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16, Bench2Drive, fixed-rig 6V or S5 work-zone evaluation" in comp["blockers"][2]
    assert "Synthetic benchmark and small real adaptation subsets" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "radar-vision perception ideas" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: SeaRaV paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.28132v1 (2026-12-17, cs.CV, comments 10 pages/5 figures/4 tables, HTML 4 tables/5 figures, paper arXiv nonexclusive-distrib 1.0; Sun Yat-sen University; no public dataset/code/weights repo or LICENSE, dataset/code/weights only promised publicly available later without URL; GitHub searches 0; snapshot 4 metadata files only)")
    print("  dataset: MMUSV-Sim(Unreal Engine 5 + Project AirSim) synthetic shipborne maritime radar-vision benchmark; 3 scenes/22 vessel models/4 times of day/5 weather; 1 radar+4 cameras at 6 m, 1 Hz; 5 radar degradation types; 22,744 synchronized samples, 90,976 PPI records, 151,854 object-level radar-vision correspondences")
    print("  method/results (未实测): RT-DETR geometry-guided radar-centric fusion with N=300 radar-initialized shared queries + PPI-to-camera projection + deformable attention + paired supervision + Hungarian association; Ours PPI AP0.5 89.18/AP75 75.38/mAP 64.89/R@0.5 96.00/P_D 82.21, visible 78.32/48.24/46.01/88.37, association mAP_rel 75.11 vs DINO PPI mAP 48.92/visible 46.52/assoc 42.13; real adaptation WHUT-MSFVessel 80.84/100/100 and Pohang Canal 61.15/96.01/86.13 with noise-augmented pretraining")
    print("  caveats: synthetic shipborne maritime scenes; dataset/code/weights not released; vessel detection/association only, no planning/control/CARLA/road AD; no CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD; no code/GPU/Unreal/CARLA run; watchlist only for radar-vision geometry-guided fusion; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
