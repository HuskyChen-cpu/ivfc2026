#!/usr/bin/env python3
"""CPU-only UniPLM paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/uniplm")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("UniPLM (Unified Physical Language Model for Autonomous Driving")
    assert d["title"] == "UniPLM: Unified Physical Language Model for Autonomous Driving"
    assert d["arxiv"] == "2612.28074"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "no comments/journal ref" in ver and "HTML 7 tables/8 figures" in ver
    assert "PDF not downloaded" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "GitHub exact-title/UniPLM search 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Weixuan Qiao", "Zichao Dong", "Xiaolu Liu", "Xin Zhan", "Junbo Chen", "Jianke Zhu"]
    aff = " ".join(d["affiliations"])
    assert "Zhejiang University" in aff and "Udeer.AI" in aff
    pp = d["project_page"]
    assert "No project page or code/weights URL" in pp
    assert "https://github.com/OpenDriveLab/OpenScene" in pp
    assert "https://huggingface.co/datasets/nvidia/PhysicalAI-Autonomous-Vehicles" in pp
    assert "UniPLM driving search 0 on 2026-12-18" in pp and "no code-release statement found" in pp
    assert "no code-release statement found" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public UniPLM code/weights/checkpoint repo or LICENSE found" in lic
    assert "InternVL3-1B" in lic and "UniLIP" in lic and "SANA-0.6B" in lic and "NAVSIM/nuPlan" in lic and "PhysicalAI-Autonomous-Vehicles" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements released" in deps
    assert "8 NVIDIA A100 GPUs" in deps and "306,152 clips of 20s" in deps and "~1,700h" in deps and "25 countries" in deps
    assert "8 NVIDIA RTX 4090 GPUs" in deps and "60 epochs" in deps and "32 clustered anchors" in deps and "3 denoising steps" in deps
    assert "no latency/FPS/FLOPs numbers in HTML" in deps and "local host lacks GPU/CUDA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public UniPLM code/weights/checkpoints released" in w
    assert "InternVL3-1B" in w and "SANA-0.6B" in w and "PhysicalAI-AV (306,152 clips/1,700h)" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public UniPLM code/weights repo or commit found" in rs
    assert "only external OpenScene GitHub and PhysicalAI HF dataset links" in rs
    assert "UniPLM driving search 0 on 2026-12-18" in rs and "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no UniPLM/InternVL3/UniLIP/SANA/NAVSIM/PhysicalAI/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28074v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 7 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and "Zhejiang University" in audit["affiliations"] and "Udeer.AI" in audit["affiliations"]
    assert "No project page/code/weights URL" in audit["project_page"] and "UniPLM driving search 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public UniPLM code/weights repo found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "InternVL3-1B" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt" in lc
    assert "no UniPLM/InternVL3/UniLIP/SANA/NAVSIM/PhysicalAI/GPU/CUDA/CARLA run" in lc and "no caches" in lc
    assert "2612.28074v1" in source and "2612.28074" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "InternVL3-1B (300M-parameter InternViT visual encoder + Qwen2.5 LLM)" in pipe
    assert "UniLIP" in pipe and "SANA-0.6B" in pipe and "6 Qwen LLM layers" in pipe
    assert "Physical Quantity Encoder" in pipe and "ego status, calibration, historical trajectory, future trajectory" in pipe
    assert "World Prior Query" in pipe and "Q_world" in pipe and "cross-attention" in pipe
    assert "flow matching" in pipe and "Dynamics-Aware Velocity Loss" in pipe and "Adaptive Latent-Frequency Perturbation" in pipe
    assert "Laplacian" in pipe and "threshold tau" in pipe
    assert "truncated diffusion policy" in pipe and "32 clustered learnable anchors" in pipe and "L=3" in pipe and "3 denoising steps" in pipe
    assert "VLM-Guided Deformable Cross-Attention" in pipe and "World Model Prior Injection" in pipe and "Physical Query Alignment" in pipe
    assert "winner-takes-all" in pipe and "Focal Loss" in pipe and "L1 regression" in pipe
    assert "PhysicalAI-Autonomous-Vehicles" in pipe and "306,152 clips" in pipe and "~1,700h" in pipe and "25 countries" in pipe
    assert "8 A100" in pipe and "batch512" in pipe and "8 RTX4090" in pipe and "60 epochs" in pipe and "batch16" in pipe
    assert "Front+Cross 3 cameras" in pipe and "FID 6.1" in pipe and "frozen LM head" in pipe
    ev = d["method"]["evaluation"]
    assert "PDMS = aggregate of NC/DAC/TTC/Comfort/EP" in ev and "paper calls non-reactive closed-loop" in ev
    assert "FID on NVIDIA PhysicalAI-Autonomous-Vehicles front-view validation" in ev
    assert "SEED/MM-Vet/MMMU/MMBench" in ev and "no measured latency/FPS/FLOPs in HTML" in ev
    assert "no CARLA runtime" in ev and "no code/weights" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "NVIDIA PhysicalAI-Autonomous-Vehicles pretraining 306,152 clips x20s (~1,700h, 25 countries, 2Hz, 448x896" in ds
    assert "NAVSIM navtrain/navtest" in ds and "Table 1 uses NAVSIM navtest" in ds
    assert "non-reactive protocol" in ds and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in ds
    t1 = mr["table1_navsim"]
    assert "UniPLM-1B 89.7 (NC99.1/DAC96.9/TTC95.9/Comf100/EP84.1)" in t1
    assert "DriveLaw 89.1 (NC99.0/DAC97.1/TTC96.7/Comf100/EP81.3)" in t1
    assert "WoTE 88.3" in t1 and "PWM 88.1" in t1 and "DiffusionDrive 88.1 (EP82.2)" in t1
    assert "ReCogDrive-8B-IL 86.5" in t1 and "Epona 86.2" in t1 and "Human 94.8" in t1
    assert "+3.2 vs ReCogDrive-8B-IL" in t1 and "+1.6 vs PWM/DiffusionDrive" in t1 and "+0.6 vs DriveLaw" in t1
    t2 = mr["table2_fid"]
    assert "DriveGAN 69.3" in t2 and "DriveDreamer 49.6" in t2 and "DrivingGPT 11.9" in t2 and "FSDrive 9.7" in t2
    assert "Epona 7.1" in t2 and "Vista 6.4" in t2 and "UniPLM-1B 6.1" in t2
    t3 = mr["table3_vlm"]
    assert "SEED 75.0 vs 73.8/75.0" in t3 and "MM-Vet 62.2 vs 60.1/62.2" in t3
    assert "MMMU 48.7 vs 46.6/48.2" in t3 and "MMBench 80.7 vs 78.6/80.6" in t3
    t4 = mr["table4_action_ablation"]
    assert "Baseline 97.3/94.7/93.0/99.5/76.2/83.7" in t4
    assert "+Physical Query Align 98.1/95.6/95.2/99.8/79.2/86.5" in t4
    assert "+VLM-Guided DCA 98.3/96.8/96.1/100/80.4/87.8" in t4
    assert "+World Prior Injection Base 98.9/97.4/95.7/100/82.0/89.2" in t4
    assert "DP-SFR 99.1/96.9/95.9/100/84.1/89.7" in t4
    t5 = mr["table5_planning_views"]
    assert "Full Set 7 cameras 88.9" in t5 and "Front Only 1 camera 89.3" in t5 and "Front+Cross 3 cameras 89.7" in t5
    assert "3-camera is optimal for planning" in t5
    t6 = mr["table6_generation_views"]
    assert "Full Set 7 cameras 11.3" in t6 and "Front+Cross 3 cameras 8.6" in t6 and "Front Only 1 camera 6.1" in t6
    assert "capacity dilution" in t6
    t7 = mr["table7_fidelity"]
    assert "Baseline MSE only 7.8" in t7 and "+Dynamics-Aware Loss 6.9" in t7 and "+Adaptive LFP 6.1" in t7
    lim = mr["limitations"]
    assert "typographical illegibility on small objects" in lim and "long-horizon drift" in lim and "beyond 4s" in lim
    assert "no measured inference latency/FPS/FLOPs in HTML" in lim and "NAVSIM non-reactive evaluation only" in lim
    assert "8xA100 + 8xRTX4090" in lim and "no CARLA0.9.16/B2D0.0.4" in lim and "no code/weights/LICENSE" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public UniPLM repo/commit/project page found" in ca["repo_check"]
    assert "UniPLM driving search 0 on 2026-12-18" in ca["repo_check"]
    assert "https://github.com/OpenDriveLab/OpenScene" in ca["repo_check"]
    assert "https://huggingface.co/datasets/nvidia/PhysicalAI-Autonomous-Vehicles" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no UniPLM/InternVL3/UniLIP/SANA/NAVSIM/PhysicalAI/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no own code/weights repo or LICENSE" in ln
    assert "InternVL3-1B/UniLIP/SANA-0.6B" in ln and "PhysicalAI-Autonomous-Vehicles" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code, weights, or LICENSE for UniPLM" in comp["blockers"][0]
    assert "no repo/project page" in comp["blockers"][0]
    assert "Front+Cross 3 cameras" in comp["blockers"][1] and "no LiDAR/radar" in comp["blockers"][1]
    assert "not S7 fixed-rig 6V+5 radar/LiDAR" in comp["blockers"][1] and "not CARLA0.9.16/B2D0.0.4" in comp["blockers"][1]
    assert "306,152 clips/1,700h" in comp["blockers"][2] and "8xRTX4090" in comp["blockers"][2]
    assert "no measured latency/FPS despite efficiency claim" in comp["blockers"][2]
    assert "small-text illegibility" in comp["blockers"][3] and ">4s autoregressive drift" in comp["blockers"][3]
    assert "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: UniPLM paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28074v1 (2026-12-17, cs.CV, no comments/journal ref, HTML 7 tables/8 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 6 authors Weixuan Qiao/Zichao Dong/Xiaolu Liu/Xin Zhan/Junbo Chen/Jianke Zhu; Zhejiang University/Udeer.AI)")
    print("  code/weights: no project page or own code/weights URL; only external OpenScene GitHub and PhysicalAI HF dataset links; GitHub exact-title/UniPLM driving search 0 on 2026-12-18; no code-release statement; snapshot 4 metadata files only (no code/, cpu_check_output.txt, commits.txt); no code/weights/data/PDF downloaded")
    print("  method: InternVL3-1B (300M InternViT + Qwen2.5, UniLIP initialization) + SANA-0.6B DiT world model with 6 Qwen LLM adapter layers + flow matching + Dynamics-Aware Velocity Loss + Adaptive Latent-Frequency Perturbation (DP-SFR); Physical Quantity Encoder (ego status/calibration/historical+future trajectory); learnable World Prior Query injected into action model; truncated diffusion action model 32 anchors/3 DiT layers/3 denoising steps, VLM-guided deformable cross-attention, world-prior cross-attention, physical query alignment, WTA Focal+L1; frozen LM head for VQA/explanations; training PhysicalAI-AV 306,152 clips x20s (~1,700h, 25 countries, 2Hz, 448x896) 8xA100 batch512 LR2e-4->1e-5, NAVSIM 60 epochs 8xRTX4090 batch16 LR1e-4->1e-5")
    print("  results (paper HTML v1, 未实测): Table 1 NAVSIM navtest UniPLM-1B 89.7 PDMS (NC99.1/DAC96.9/TTC95.9/Comf100/EP84.1) vs DriveLaw 89.1, WoTE 88.3, PWM 88.1, DiffusionDrive 88.1, ReCogDrive-8B-IL 86.5, Epona 86.2, Human 94.8; Table 2 front-view FID 6.1 vs Vista 6.4/Epona 7.1/DriveDreamer 49.6; Table 3 SEED 75.0/MM-Vet 62.2/MMMU 48.7/MMBench 80.7; Table 4 action ablation baseline 83.7 -> +Physical Query Align 86.5 -> +VLM-Guided DCA 87.8 -> +World Prior Injection 89.2 -> DP-SFR 89.7; Table 5 planning views Front+Cross 3 cams 89.7 vs 7 cams 88.9/Front 89.3; Table 6 generation FID Front 6.1 vs 3 8.6 vs 7 11.3; Table 7 MSE 7.8 -> Dynamics 6.9 -> LFP 6.1")
    print("  caveats: no code/weights/LICENSE; paper claims efficiency/latency avoidance but reports NO measured latency/FPS/FLOPs in HTML (only 3 DiT layers/3 denoising steps/decoupled architecture qualitative); NAVSIM non-reactive only, no CARLA/real vehicle; small-text illegibility and >4s autoregressive drift; 8xA100 + 8xRTX4090 training; no LiDAR/radar, no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 VLM world-action decoupling/world prior/physical encoder watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
