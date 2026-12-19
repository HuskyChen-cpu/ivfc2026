#!/usr/bin/env python3
"""CPU-only CrashTransfer paper/HTML/project-page metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/crashtransfer")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("CrashTransfer")
    assert d["title"] == "CrashTransfer: Evaluating Autonomous Vehicle Safety with Dashcam Crash-Conditioned World Models"
    assert d["arxiv"] == "2612.03058"
    assert "v2" in d["version"] and "2026-12-02" in d["version"] and "2026-12-11" in d["version"]
    assert "cs.RO" in d["version"] and "cs.CV" in d["version"] and "11 tables, 5 figures" in d["version"]
    assert "HTML 11 tables/5 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"] and "no public implementation/weights" in d["version"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Kensuke Nakamura" and d["authors"][-1] == "Sushant Veer"
    aff = " ".join(d["affiliations"])
    assert "Carnegie Mellon University" in aff and "NVIDIA" in aff and "University of Washington" in aff and "Stanford University" in aff
    assert "internship at NVIDIA" in aff
    assert d["project_page"] == "https://kensukenk.github.io/CrashTransfer/"
    assert "CC BY 4.0" in d["license"]["paper"]
    repo = d["license"]["repo"]
    assert "No public implementation code/weights/checkpoints found" in repo
    assert "project-website repo only" in repo and "no LICENSE/API None" in repo
    assert "f9f82a27" in repo and "39 jpg + 39 mp4 + 2 png" in repo and "CrashTransfer.pdf 7,254,603B" in repo
    assert "nvidia/PhysicalAI-Autonomous-Vehicles-Halos-Scenario-Transfer" in repo
    assert "375 synthesized driving logs will release upon acceptance" in repo
    deps = d["license"]["deps"]
    assert "Cosmos3-Nano 8B" in deps and "Alpamayo-1.5-10B" in deps
    assert "Gemini 3.8 Flash" in deps and "SAM 3.1" in deps and "AlpaSim" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public CrashTransfer world-model adapters/implementation/weights" in d["weights"]["available"]
    ca = d["code_audit"]
    assert "project-website repo only, NOT implementation" in ca["repo_check"]
    assert "f9f82a27f578b11e96f9a6fdb27c77914f8f8ea7" in ca["repo_check"]
    assert "91 entries/88 blobs/178,834,772B" in ca["repo_check"] and "license None" in ca["repo_check"]
    assert "Snapshot 4 metadata files only" in ca["contents"] and "no code/ or cpu_check_output.txt" in ca["contents"]
    assert audit["repo_verified"] is True and audit["repo_link"] == "https://github.com/kensukenk/CrashTransfer"
    assert "Project-website repo only" in audit["repo_status"] and "license None" in audit["repo_status"]
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 5
    assert audit["paper_date"] == "2026-12-11" and audit["paper_v1_date"] == "2026-12-02"
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2612.03058v2" in source and "CrashTransfer: Evaluating Autonomous Vehicle Safety with Dashcam Crash-Conditioned World Models" in source
    assert "11 tables/5 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "2026-12-11" in abstract and "CC BY 4.0" in abstract
    assert "10 policies/235 scenarios/20.9%" in source and "11 policies/375 scenarios/18.4%" in source

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "Nexar dashcam footage >24K videos" in ds and "PhysicalAI-AV nominal fleet" in ds
    assert "7 representative interaction classes × 50 observation histories from D_safe = 350 test targets" in ds
    assert "759 preference triplets + 1,661 class annotations" in ds
    assert "375 reconstructed simulator-ready scenarios" in ds and "127 rear-end" in ds and "119 cut-in" in ds
    t1 = mr["table1_retrieval"]
    assert "Raw (8192-D) 30.56/22.22, 40.28/43.89" in t1
    assert "+ PCA (256-D) 36.11/31.94, 55.56/53.06" in t1
    assert "+ SupCon + preference 83.33/75.28, 84.72/87.50" in t1
    t2 = mr["table2_bestofn"]
    assert "Base 23.1 [19.4,26.9], 0.729" in t2 and "4.957 [4.931,4.980]" in t2 and "1.883 [1.843,1.920]" in t2
    assert "FullFT 64.0 [59.7,68.3], 1.457" in t2 and "Attn.LoRA 61.7 [57.1,66.3], 1.397" in t2
    assert "NoMLP 76.6 [72.6,80.6], 1.634" in t2
    assert "Ours 73.1 [68.9,77.4], 1.591 [1.520,1.660], 4.809 [4.757,4.857], 1.631 [1.569,1.691]" in t2
    t3 = mr["table3_closed_loop"]
    assert "11 policy configurations, same 375 reconstructed scenarios" in t3
    assert "Const. Vel (0 cam, non-learned) 48.3/20.3/26.0" in t3
    assert "BADAS 3.0 (1, SL) 21.1/10.7/61.4" in t3
    assert "Qwen-Drive no RL (3, SL) 36.5/9.1/48.0" in t3 and "Qwen-Drive (3, SL+RL) 39.5/15.2/37.3" in t3
    assert "Alpamayo 2-S (6, SL+RL) 24.8/7.7/62.3" in t3
    assert "Alpamayo 2-E (6, SL+RL) 18.4/2.4/73.1 best" in t3
    assert "v1 HTML earlier reported 10 policies/235 scenarios/20.9%" in t3
    assert "total 1,661 labels; unclear 9" in mr["table5_taxonomy"]
    assert "65,792" in mr["table7_params"] and "227,377,152" in mr["table7_params"] and "75,497,472" in mr["table7_params"]
    assert "UniPC sampler, 35 denoising steps" in mr["table10_inference"] and "736x544" in mr["table10_inference"]
    rp = mr["replay_protocol"]
    assert "AlpaSim closed-loop 8s window" in rp and "policy controls ego 6s" in rp and "replan every 0.1s" in rp
    lim = mr["limits"]
    assert "agents already existing in source driving log" in lim and "Gaussian-splat asset" in lim
    assert "reference following depends on noise seed" in lim and "best-of-N" in lim
    assert "v1/project page stale numbers" in lim and "CARLA0.9.16/B2D0.0.4/fixed-rig6V" in lim
    assert "8B generator tower of Cosmos3-Nano" in d["method"]["pipeline"]
    assert "Gemini 3.8 Flash" in d["method"]["pipeline"] and "AlpaSim" in d["method"]["pipeline"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public implementation code/weights/checkpoints" in comp["blockers"][0]
    assert "Cosmos3-Nano" in comp["blockers"][1] and "Alpamayo-1.5-10B" in comp["blockers"][1]
    assert "agents already in source log" in comp["blockers"][2] and "AlpaSim" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1] and "未实测" in audit["notes"]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert "CrashTransfer" in source and "CrashTransfer" in abstract

    print("OK: CrashTransfer paper/HTML v2/project-page metadata contract check (CPU only).")
    print("  arXiv 2612.03058v2 (v1 2026-12-02/v2 2026-12-11, cs.RO/cs.CV, comments 11 tables/5 figures, no journal ref, HTML 11 tables/5 figures, PDF not downloaded, paper CC BY 4.0; 9 authors Kensuke Nakamura/Wenhao Ding/Ran Thomas Tian/Apoorva Sharma/Karen Leung/Boris Ivanovic/Marco Pavone/Andrea Bajcsy/Sushant Veer; Carnegie Mellon University/NVIDIA/University of Washington/Stanford University)")
    print("  release: no public implementation/weights/checkpoints; GitHub kensukenk/CrashTransfer is static project-website repo only (commit f9f82a27f578b11e96f9a6fdb27c77914f8f8ea7 2026-12-06; API size 174,315KB; 1 star/0 forks; license None; 5 commits; 39 jpg/39 mp4/2 png/CrashTransfer.pdf 7,254,603B/static site; tree 91 entries/88 blobs/178,834,772B); project page https://kensukenk.github.io/CrashTransfer/ links HF dataset nvidia/PhysicalAI-Autonomous-Vehicles-Halos-Scenario-Transfer (not downloaded/verified); 375 logs to release upon acceptance; snapshot 4 metadata files only (no code/ or cpu_check_output.txt)")
    print("  method: reference-conditioned Cosmos3-Nano 8B video world model (frozen backbone + projector 65,792 + 36 modulation H->6H 227.4M + 36 residual MLP 75.5M ~302.9M trainable; 256-D reference embedding from Alpamayo-1.5-10B VLM 8192-D/PCA; SupCon+preference 759 triplets/1,661 labels/21 categories; 1.6s 9-frame monocular history -> 6.4s future 32 frames@5FPS 736x544; UniPC35/CFG1.5; 75% Nexar D_unsafe +25% PhysicalAI-AV D_safe; train 5,000 steps lr1.5e-4 batch256); agentic Gemini 3.8 Flash + SAM 3.1 + 3D cuboid/inverse dynamics + edit-render-compare AlpaSim Gaussian-splat trajectory reconstruction; 7 interaction classes x50 histories=350 targets; 375 reconstructed scenarios; AlpaSim 8s closed-loop window (2s authored + 6s policy, non-ego authored, 0.1s step/replan) 11 policies 0-6 cams")
    print("  results (paper v2, 未实测): Table1 retrieval +SupCon+preference P@1/P@5 83.33/75.28 within-val, 84.72/87.50 within-labeled; Table2 Best-of-24 350 targets Base success23.1%/outcome.729/physics4.957/comm1.883, FullFT64.0/1.457/4.797/1.629, Attn.LoRA61.7/1.397/4.823/1.654, NoMLP76.6/1.634/4.774/1.551, Ours73.1/1.591/4.809/1.631; Table3 11 policies on 375 scenarios Collision/Off-road/Progress: ConstVel48.3/20.3/26.0, VaVAM34.4/40.0/22.6, DriveWAM46.9/12.0/31.0, DriveWAM-noVLM43.2/12.5/37.5, SimWAM71.2/8.8/19.7, BADAS3.0 21.1/10.7/61.4, Qwen-Drive-noRL36.5/9.1/48.0, Qwen-Drive39.5/15.2/37.3, Alpamayo1.5 28.8/20.8/45.5, Alpamayo2-S24.8/7.7/62.3, Alpamayo2-E18.4/2.4/73.1 best; v1/project page stale 10 policies/235 scenarios/20.9%")
    print("  caveats: only agents already in source log with existing trajectory+Gaussian-splat asset reconstructable; WM map/background inconsistency ill-suited; seed-dependent reference following; best-of-N selection costly; no public implementation/weights, static project-site repo no LICENSE; 375 logs not released, HF dataset not downloaded/verified; external Cosmos3-Nano/Alpamayo/SAM/Gemini/AlpaSim/policy weights/data absent; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 crash/near-miss scenario generation/world-model evaluation watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
