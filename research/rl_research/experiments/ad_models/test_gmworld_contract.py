#!/usr/bin/env python3
"""CPU-only GMWorld paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/gmworld")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("GMWorld (Geometry-Aware Multimodal Generation for Autonomous Driving")
    assert d["title"] == "GMWorld: Geometry-Aware Multimodal Generation for Autonomous Driving"
    assert d["arxiv"] == "2612.28461"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "comments 18 pages, 12 figures" in ver and "HTML 11 tables/12 figures" in ver
    assert "no journal ref" in ver and "PDF not downloaded" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "GitHub exact-title/GMWorld autonomous-driving search 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Jinlong Wang", "Yuang Jia", "Junhong Lin", "Linhui Wang", "Siyuan Lu", "Yaoyi Li", "Lin Cheng", "Wei Gao"]
    aff = " ".join(d["affiliations"])
    assert "Peking University" in aff and "Yinwang Intelligent Technology" in aff and "gaowei262@pku.edu.cn" in aff
    pp = d["project_page"]
    assert "No project page or code/weights URL" in pp and "no external repo links" in pp
    assert "GitHub exact-title and GMWorld autonomous-driving search total_count 0" in pp and "2026-12-18" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public GMWorld code/weights repo or LICENSE found" in lic
    assert "nuScenes" in lic and "Wan2.1-T2V-1.3B" in lic and "Qwen3-VL-Plus" in lic and "UniDepthV2-ViT-L/14" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements released" in deps and "30-block Wan2.1-T2V-1.3B DiT backbone" in deps
    assert "LiDAR VAE trained 50k steps" in deps and "joint generation 50k steps + geometric fine-tune 5k steps" in deps
    assert "global batch 8" in deps and "inference 50 uniform Euler steps CFG 3.0" in deps
    assert "six-view 432x768" in deps and "LiDAR range-intensity 32x1024" in deps and "17 frames at 12Hz" in deps
    assert "training GPU hardware/VRAM/time not reported" in deps and "no latency/FPS/FLOPs/param count numbers in HTML" in deps
    assert "local host lacks GPU/CUDA/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public GMWorld code/weights/checkpoints or generated dataset released" in w
    assert "Wan2.1-T2V-1.3B" in w and "UniDepthV2-ViT-L/14" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public GMWorld code/weights repo or commit found" in rs
    assert "no own code URL or external repo links" in rs and "GitHub exact-title and GMWorld autonomous-driving search total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no GMWorld/UniDriveDreamer/BEVFusion/nuScenes/Wan2.1/UniDepthV2/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28461v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_pages"] == 18 and audit["paper_tables"] == 11 and audit["paper_figures"] == 12
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 12
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and "Peking University" in audit["affiliations"][0] and "Yinwang" in audit["affiliations"][1]
    assert "No project page/code/weights URL" in audit["project_page"] and "GMWorld autonomous-driving search total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public GMWorld code/weights repo found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "UniDepthV2-ViT-L/14" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt" in lc
    assert "no GMWorld/UniDriveDreamer/BEVFusion/nuScenes/Wan2.1/UniDepthV2/GPU/CUDA/CARLA run" in lc and "no caches" in lc
    assert "2612.28461v1" in source and "2612.28461" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "conditional joint distribution p_theta(X_C, X_L | C, G)" in pipe and "single-stage shared flow-matching time t" in pipe
    assert "modality-specific VAEs" in pipe and "30-block Wan2.1-T2V-1.3B DiT backbone" in pipe and "joint self-attention" in pipe
    assert "Ray Geometry Prior (RGP)" in pipe and "6-D Plucker" in pipe and "32 log-spaced distances from 2..100m" in pipe
    assert "128 camera candidates per LiDAR query / 32 LiDAR candidates per camera query" in pipe
    assert "Bidirectional Geometric Interaction (BGI)" in pipe and "null candidate" in pipe and "cosine schedules" in pipe
    assert "camera-to-LiDAR placed shallower blocks {6,16}" in pipe and "LiDAR-to-camera deeper blocks {24,28}" in pipe
    assert "Reliability-aware Geometric Refinement (RGR)" in pipe and "training-only" in pipe and "H0=0.35" in pipe and "sigma0=12m" in pipe
    assert "lambda_r=0.02" in pipe and "disabled at inference" in pipe
    assert "flow-matching MSE" in pipe and "LiDAR VAE" in pipe and "Unified Latent Anchoring" in pipe
    assert "XPD" in pipe and "XIA" in pipe and "XOC" in pipe and "XDAS" in pipe and "XMC" in pipe
    assert "UniDepthV2-ViT-L/14" in pipe and "at least 128 pairs" in pipe and "32x1024 grid" in pipe
    ev = d["method"]["evaluation"]
    assert "nuScenes" in ev and "six-view camera images 432x768" in ev and "two-channel LiDAR range-intensity maps 32x1024" in ev
    assert "17 frames at 12Hz" in ev and "Qwen3-VL-Plus" in ev
    assert "FID/FVD" in ev and "MMD" in ev and "JSD" in ev and "XPD/XIA/XOC/XDAS/XMC" in ev
    assert "BEVFusion" in ev and "8k/12k generated samples" in ev and "no closed-loop/CARLA/real vehicle/latency evaluation" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "nuScenes six-view 432x768 camera" in ds and "2-channel LiDAR range-intensity 32x1024" in ds
    assert "17 frames at 12Hz" in ds and "BEVFusion downstream 3D detection" in ds
    assert "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/radar/S5/LEAD" in ds and "no latency/FPS/VRAM/training hardware numbers" in ds
    t1 = mr["table1_camera"]
    assert "UniDriveDreamer 2.81/11.44" in t1 and "GMWorld 2.72/8.83" in t1 and "FVD -22.81%" in t1
    assert "Genesis 4.24/16.95" in t1 and "UniScene 6.12/70.52" in t1 and "DriveDreamer 14.90/340.80" in t1
    t2 = mr["table2_lidar"]
    assert "UniDriveDreamer 0.27/0.039" in t2 and "GMWorld 0.13/0.027" in t2 and "MMD -51.85%" in t2
    assert "LiDARCrafter 0.42/0.031" in t2 and "LiDARVAE 11.00/–" in t2
    t3 = mr["table3_crossmodal"]
    assert "UniDriveDreamer 83.46/78.14/72.68/62.48/72.89/0.933" in t3
    assert "GMWorld 85.91/79.75/73.74/67.78/75.83/0.860" in t3
    assert "+2.94 XMC/+5.30 XDAS" in t3 and "DAS -7.82%" in t3
    assert "99.65% XPD/XDAS, 99.37% XIA/XOC, 99.79% clips" in t3
    t4 = mr["table4_ablation"]
    assert "baseline joint camera-LiDAR 3.264/14.336/2.068/0.427" in t4
    assert "+RGP 2.773/8.863/1.360/0.294" in t4 and "+BGI 2.731/8.694/1.279/0.279" in t4
    assert "+RGR (full) 2.722/8.827/1.257/0.272" in t4
    t5 = mr["table5_layers"]
    assert "Earlier {4,14}/{22,26} 2.749/8.816/1.299/0.284" in t5
    assert "Later {7,17}/{25,29} 2.752/8.738/1.304/0.279" in t5
    assert "Default {6,16}/{24,28} 2.722/8.827/1.257/0.272" in t5
    t6 = mr["table6_bgi"]
    assert "w/o null candidate 2.723/8.760/1.273/0.278" in t6
    assert "constant schedule 2.729/9.031/1.246/0.274" in t6 and "full BGI 2.722/8.827/1.257/0.272" in t6
    t7 = mr["table7_downstream"]
    assert "real data only mAP 68.52/NDS 71.38" in t7
    assert "real + 8k GMWorld samples 68.98/71.63 (+0.46 mAP/+0.25 NDS)" in t7
    assert "real + 12k samples 69.06/71.71 (+0.54 mAP/+0.33 NDS)" in t7
    sup = mr["tables_s1_s4"]
    assert "Qwen3-VL-Plus multi-view scene captioning prompts" in sup
    assert "GMWorld 99.65%/99.37%/99.79%, XMC 75.83" in sup
    assert "2 layers 2.7417/8.7495/0.1259/0.0274" in sup and "8 layers 2.7170/8.6756/0.1294/0.0278" in sup
    assert "4 default 128/32 2.7220/8.8267/0.1257/0.0272" in sup
    assert "full RGR 2.7220/8.8267/0.1257/0.0272" in sup
    lim = mr["limitations"]
    assert "No explicit Limitations section" in lim and "nuScenes-only offline generation/evaluation" in lim
    assert "no CARLA/closed-loop/real-vehicle test" in lim and "no public code/weights/generated data released" in lim
    assert "no training hardware/GPU count/time, parameter count, latency/FPS/VRAM numbers in HTML" in lim
    assert "downstream detection gain small (+0.54 mAP/+0.33 NDS with 12k synthetic samples)" in lim
    assert "UniDepthV2-L/14" in lim and "RGR is training-only and disabled at inference" in lim
    assert "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/radar/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public GMWorld code/weights repo found" in ca["repo_check"]
    assert "no own code URL or external repo links" in ca["repo_check"] and "GMWorld autonomous-driving search total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no GMWorld/UniDriveDreamer/BEVFusion/nuScenes/Wan2.1/UniDepthV2/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no GMWorld code/weights repo or LICENSE" in ln
    assert "Wan2.1-T2V-1.3B" in ln and "UniDepthV2-ViT-L/14" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public GMWorld code/weights/generated data or LICENSE" in comp["blockers"][0]
    assert "nuScenes-based six-view camera 432x768 + LiDAR range-intensity 32x1024" in comp["blockers"][1]
    assert "not a policy/planner" in comp["blockers"][1] and "not S7 fixed-rig 6V+5 radar/LiDAR" in comp["blockers"][1]
    assert "Wan2.1-T2V-1.3B 30-block DiT backbone" in comp["blockers"][2] and "50k+5k training steps global batch8" in comp["blockers"][2]
    assert "training GPU/time and latency not reported" in comp["blockers"][2]
    assert "Offline generation-only quality/consistency evaluation" in comp["blockers"][3]
    assert "downstream BEVFusion gain small" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: GMWorld paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28461v1 (2026-12-17, cs.CV, comments 18 pages, 12 figures, no journal ref, HTML 11 tables/12 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 8 authors Jinlong Wang/Yuang Jia/Junhong Lin/Linhui Wang/Siyuan Lu/Yaoyi Li/Lin Cheng/Wei Gao, Peking University Shenzhen Graduate School/Yinwang Intelligent Technology)")
    print("  code/weights: no project page/code/weights URL or external repo links; GitHub exact-title/GMWorld autonomous-driving search total_count 0 on 2026-12-18; snapshot 4 metadata files only (no code/, cpu_check_output.txt, commits.txt); no code/weights/data/PDF downloaded")
    print("  method: single-stage geometry-aware joint six-view camera video (432x768) + LiDAR range-intensity (32x1024) generation, 17 frames@12Hz, shared 30-block Wan2.1-T2V-1.3B DiT + modality VAEs (LiDAR VAE Wan2.1-init, 50k steps LR5e-5); RGP (6-D Plucker G-PE + 32 log-spaced 2-100m candidate graph, 128 camera/32 LiDAR candidates), BGI (null candidate + cosine schedules, blocks {6,16}/{24,28}), RGR (training-only range feedback H0=.35/sigma0=12m, lambda_r=.02, disabled at inference); X-Metric XPD/XIA/XOC/XDAS/XMC + DAS with UniDepthV2-ViT-L/14; 50k+5k steps global batch8 AdamW wd0, LR2e-5/5e-4/2e-6; inference 50 Euler steps CFG3.0")
    print("  results (paper HTML v1, 未实测): Table 1 camera FID/FVD 2.72/8.83 vs UniDriveDreamer 2.81/11.44 (FVD -22.81%), Genesis 4.24/16.95, UniScene 6.12/70.52; Table 2 LiDAR MMD 0.13x10^-4/JSD 0.027 vs UniDriveDreamer 0.27/0.039 (MMD -51.85%), LiDARCrafter 0.42/0.031; Table 3 XPD/XIA/XOC/XDAS/XMC 85.91/79.75/73.74/67.78/75.83 vs UniDriveDreamer 83.46/78.14/72.68/62.48/72.89, DAS 0.860 vs 0.933 (XMC +2.94, XDAS +5.30, DAS -7.82%); Table 4 ablation baseline 3.264/14.336/2.068/.427 -> +RGP 2.773/8.863/1.360/.294 -> +BGI 2.731/8.694/1.279/.279 -> +RGR 2.722/8.827/1.257/.272; Table 7 BEVFusion 3D detection real 68.52 mAP/71.38 NDS -> +8k 68.98/71.63 -> +12k 69.06/71.71 (+0.54/+0.33)")
    print("  caveats: no explicit Limitations section; nuScenes offline generation only, no CARLA/closed-loop/real vehicle; no code/weights/generated data/License; no training GPU/time/params/latency/FPS/VRAM numbers; X-Metric needs UniDepthV2-L/14 + real val calibration; downstream gain small on one BEVFusion; no CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD; S7/S5 joint camera-LiDAR generation/X-Metric watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
