#!/usr/bin/env python3
"""CPU-only BoschDreams-7V paper/HTML/project-page metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/boschdreams7v")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("BoschDreams-7V")
    assert d["title"] == "BoschDreams-7V: Controllable Surround-View Video World Model for Long-Horizon Autonomous Driving"
    assert d["arxiv"] == "2611.36334"
    assert "v2" in d["version"] and "2026-11-26" in d["version"] and "2026-12-09" in d["version"]
    assert "cs.CV" in d["version"] and "cs.AI" in d["version"] and "Technical Reports Homepage" in d["version"]
    assert "HTML 15 numbered tables/16 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"] and "no public code/weights/data" in d["version"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Chaokang Jiang" and d["authors"][-1] == "Frank Zhang"
    aff = " ".join(d["affiliations"])
    assert "Robert Bosch (CN) XC-AS/ENG World Model Team" in aff
    assert "Bosch XC World Model Team" in aff and "Robert Bosch GmbH" in aff
    assert d["project_page"] == "https://jiangchaokang.github.io/boschdreams-7v-report"
    assert "CC BY 4.0" in d["license"]["paper"]
    repo = d["license"]["repo"]
    assert "No public code/model/dataset repository or weights" in repo
    assert "static technical-report/film/demo site" in repo
    assert "no code/GitHub/weights/dataset links" in repo and "mailto Chaokang.JIANG@cn.bosch.com" in repo
    assert "64,580 clips/664h/23.9M frames/167.4M images" in repo
    deps = d["license"]["deps"]
    assert "32 GPUs" in deps and "36.2 GiB" in deps and "GPU / DCU unspecified model in Table 1" in deps
    assert "T-Head PPU/Hygon DCU" in deps and "14.0 GiB" in deps and "31.6 GiB" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public BoschDreams-7V code/weights/checkpoints" in d["weights"]["available"]
    ca = d["code_audit"]
    assert "No public code repository found" in ca["repo_check"]
    assert "static technical-report/film/demo site" in ca["repo_check"] and "GitHub exact-title search 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files only" in ca["contents"] and "no code/ or cpu_check_output.txt" in ca["contents"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert audit["paper_tables"] == 15 and audit["paper_figures"] == 16
    assert audit["paper_html_tables"] == 15 and audit["paper_html_figures"] == 16
    assert audit["paper_date"] == "2026-12-09" and audit["paper_v1_date"] == "2026-11-26"
    assert audit["paper_license"] == "CC BY 4.0"
    assert "No public code/weights/dataset repository" in audit["repo_status"]
    assert "GitHub exact-title search 0" in audit["repo_status"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2611.36334v2" in source and "BoschDreams 7V: Controllable Video World Model for Long-Horizon Driving" in source
    assert "15 numbered tables/16 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "2026-12-09" in abstract and "CC BY 4.0" in abstract
    assert "BoschDreams-7V: Controllable Surround-View Video World Model" in abstract

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "64,580 clips" in ds and "664h" in ds and "23.9M surround frames" in ds and "167.4M camera images" in ds
    assert "1280x720@10Hz" in ds and "1,000 held-out test clips + 976 val" in ds
    assert "62,604 train = 44,242" in ds and "18,362" in ds
    assert "600-scene subset" in ds and "frames 1-100 at 10Hz" in ds and "832x480" in ds
    assert "0.14 FPS" in mr["table2_curriculum"] and "82.12" in mr["table2_curriculum"] and "ADE7.56" in mr["table2_curriculum"]
    assert "0.16 FPS" in mr["table2_curriculum"] and "135.61" in mr["table2_curriculum"] and "ADE16.41" in mr["table2_curriculum"]
    assert "6.63 FPS" in mr["table2_curriculum"] and "128.44" in mr["table2_curriculum"] and "ADE10.27" in mr["table2_curriculum"]
    assert "FVD80.97/ADE5.39" in mr["table2_curriculum"] and "FVD92.02/FW83.59/ADE5.17" in mr["table2_curriculum"]
    assert "FVD84.35/FW83.12/ADE4.90" in mr["table2_curriculum"] and "48-latent/18.9s+replay" in mr["table2_curriculum"]
    assert "21.97->24.09 (+2.12dB)" in mr["table3_fixer"]
    assert "23.38->24.64 (+1.26dB)" in mr["table3_fixer"] and "4.37->3.08 (-29.6%)" in mr["table3_fixer"]
    assert "257.1->167.9 (-34.7%)" in mr["table3_fixer"] and "317.5->262.0 (-17.5%)" in mr["table3_fixer"]
    assert "up to +2.12dB PSNR" in mr["table3_fixer"] and "FID up to -38.0%" in mr["table3_fixer"]
    assert "FVD up to -45.7%" in mr["table3_fixer"] and "FBD up to -25.6%" in mr["table3_fixer"]
    assert "480p 1-step (10.85 FPS)" in mr["table4_main"] and "FVD80.19 (FW74.93)" in mr["table4_main"]
    assert "ADE7.02m/DTW411.6/FTD65.39/Match307.78/Conf126.10" in mr["table4_main"]
    assert "720p 4-step (2.03 FPS)" in mr["table4_main"] and "FVD84.35" in mr["table4_main"]
    assert "ADE4.90/DTW284.8/FTD55.48/Match380.50/Conf183.25" in mr["table4_main"]
    assert "Cosmos-Transfer 2.5 7V FVD106.99/ADE14.50/Match415.67" in mr["table4_main"]
    assert "best surround view (single) FVD100.04" in mr["table4_main"]
    assert "Cosmos 2.5 1V FVD260.97/ADE20.13" in mr["table4_main"]
    assert "OmniDreams-1V FVD199.23/ADE13.49" in mr["table4_main"]
    assert "Wan2.2 FVD713.69 and only 1/600 valid SLAM scene" in mr["table4_main"]
    assert "GT measured reference" in mr["table4_main"]
    assert "106.99->430.91 (4.03x surge, no causal KV)" in mr["table5_long_horizon"]
    assert "128.44->373.58" in mr["table5_long_horizon"] and "80.97->124.91" in mr["table5_long_horizon"]
    assert "80.19->119.53 (-68.0% late-window FVD vs Stage III)" in mr["table5_long_horizon"]
    assert "84.35->99.67" in mr["table5_long_horizon"] and "photometrically stable past 209s" in mr["table5_long_horizon"]
    assert "544/552/571 out of 600" in mr["table6_ablation"]
    assert "10.85 FPS/FVD80.19/FW74.93/ADE7.02" in mr["table6_ablation"]
    assert "8.62 FPS/FVD80.93/ADE5.66" in mr["table6_ablation"]
    assert "6.63 FPS/FVD92.02/ADE5.17" in mr["table6_ablation"]
    assert "2.03 FPS/FVD84.35/ADE4.90" in mr["table6_ablation"]
    rig = mr["table9_rig"]
    assert "FW" in rig and "HFOV120deg/yaw -0.3deg" in rig and "30deg/+0.1deg" in rig
    assert "120deg/+49.9deg" in rig and "120deg/-49.8deg" in rig
    assert "70deg/+129.9deg" in rig and "70deg/-129.5deg" in rig and "30deg/+180.0deg" in rig
    assert "Not fixed-rig 6V" in rig
    cfg = mr["table10_config"]
    assert "480x832" in cfg and "1560 tokens/camera" in cfg and "704x1280" in cfg and "3520 tokens/camera" in cfg
    assert "chunk 2 latents/8 display frames (0.8s@10Hz)" in cfg and "6 latents (2.4s)" in cfg
    assert "14.0GiB total (2.0GiB/GPU) 480p / 31.6GiB (4.5GiB/GPU) 720p" in cfg
    assert "28 DiT blocks width2048 16 heads d_k128" in cfg and "rank-32" in cfg
    assert "32 GPUs population128" in cfg and "36.2 GiB peak per-GPU memory" in cfg and "0.26%-0.73%" in cfg
    eff = mr["table11_efficiency"]
    assert "1577ms/5.07/35.51/1.00x" in eff and "1467/5.45/38.17/1.07x" in eff
    assert "1438/5.56/38.94/1.10x" in eff and "1206/6.63/46.43/1.31x" in eff
    assert "928/8.62/60.34/1.70x" in eff and "737ms/10.85/75.98/2.14x" in eff
    assert "4500ms/1.78/12.44/1.00x" in eff and "4166/1.92/13.44/1.08x" in eff
    assert "3945/2.03/14.20/1.14x" in eff and "~737ms" in eff and "800ms (1.25Hz)" in eff
    ag = mr["agent_closed_loop"]
    assert "fleet failure ticket" in ag and "occluded pedestrian jaywalking" in ag
    assert "kinematic bicycle + IDM agents at 10Hz" in ag and "800ms chunk boundaries (1.25Hz)" in ag
    assert "No public code/quantitative closed-loop planner DS/SR results in HTML" in ag
    lim = mr["limits"]
    assert "Proprietary 64,580-clip/664h corpus and model/weights/code not released" in lim
    assert "32 GPUs/population128" in lim and "36.2 GiB" in lim
    assert "720p 4-step tier only 2.03 FPS" in lim and "Table 1 GPU / DCU" in lim and "T-Head PPU/Hygon DCU" in lim
    assert "fixed-rig 6V FOV64-89/5 radar" in lim and "no LiDAR/radar rendering" in lim
    assert "480p 1-step has lowest FVD but worse ADE/geometry" in lim
    assert "cross-resolution caveat" in lim and "qualitative/descriptive only" in lim
    assert "CARLA0.9.16/Bench2Drive0.0.4" in lim

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/dataset" in comp["blockers"][0]
    assert "Proprietary 7-camera rig" in comp["blockers"][1] and "no LiDAR/radar" in comp["blockers"][1]
    assert "Table 1 GPU / DCU" in comp["blockers"][2] and "720p 4-step only 2.03 FPS" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1] and "未实测" in audit["notes"]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert "BoschDreams" in source and "BoschDreams" in abstract

    print("OK: BoschDreams-7V paper/HTML/project-page metadata contract check (CPU only).")
    print("  arXiv 2611.36334v2 (v1 2026-11-26/v2 2026-12-09, cs.CV/cs.AI, comments Technical Reports Homepage, no journal ref, HTML 15 numbered tables/16 figures, PDF not downloaded, paper CC BY 4.0; 5 authors Chaokang Jiang/Yucai Bai/Wenbin He/Peng Zhou/Frank Zhang; project page affiliation Robert Bosch (CN) XC-AS/ENG World Model Team, BibTeX Bosch XC World Model Team/Robert Bosch GmbH, HTML title block Bosch XC World Model Team)")
    print("  release: no public code/weights/dataset; project page https://jiangchaokang.github.io/boschdreams-7v-report static technical-report/film/demo site with no code/GitHub/weights/dataset links (mailto Chaokang.JIANG@cn.bosch.com); GitHub exact-title search 0 (2026-12-17); snapshot 4 metadata files only (no code/ or cpu_check_output.txt); proprietary 64,580-clip/664h/23.9M-frame corpus not released")
    print("  method: state-decoupled 7-camera controllable video world model; explicit kinematic bicycle+IDM 10Hz simulator projects HDMap+3D boxes into 7 calibrated cameras (FW120/FT30/CL120/CR120/RL70/RR70/RT30); causal 3D VAE 16ch 8x space/4x time + channel-concatenated layout; 28-block causal DiT D2048/16heads/d_k128 sparse 7-undirected/14-directed rig-graph cross-view attention; four-stage curriculum I teacher -> II causal student -> III Self-Forcing DMD -> IV Antiphon Forcing (LAK DINOv3/V-JEPA2/color +5-class probe, rank-32 writer/denoiser LoRA, decoder VJP memory backprop H2, 48-latent/18.9s, 32 GPUs); streaming L=2 latent/8-frame 10Hz chunks, 6-latent KV window, sigma_write .13, CFG1, RoPE rebasing, compiled FP8; 3DGS flow-bridge fixer; AI-agent fleet-failure-ticket counterfactual world loop + 1.25Hz ego control")
    print("  results (paper/project page, 未实测): 480p 1-step 10.85 FPS, 7V FVD80.19 (FW74.93), ADE7.02m, late-window FVD119.53 (-68.0% vs Stage III); 720p 4-step 2.03 FPS, FVD84.35, ADE4.90m, Match380.50; Cosmos-Transfer 2.5 7V FVD106.99/ADE14.50 and late 430.91 (4.03x surge); 3DGS fixer mean PSNR23.38->24.64 (+1.26dB, up to +2.12), FID -29.6% (up to -38.0%), FVD -34.7% (up to -45.7%), FBD -17.5%; 480p 4-step eager 1577ms/5.07 FPS -> compile+FP8 1206ms/6.63 -> 2-step 928ms/8.62 -> 1-step 737ms/10.85 FPS (75.98 aggregate, 2.14x); 720p 4-step FP8 3945ms/2.03 FPS")
    print("  caveats: proprietary corpus/model/code/weights unavailable; training 32 GPUs/36.2GiB per-GPU VJP; 720p 4-step not real-time; 480p 1-step FP8 timing on unspecified GPU/DCU (Table 1 GPU / DCU; T-Head PPU/Hygon DCU shims); 7-camera rig differs fixed-rig 6V FOV~64-89+5 radar, RGB only (no LiDAR/radar); speed-geometry trade-off; 600-scene subset/cross-resolution caveat; AI agent loop qualitative no closed-loop DS/SR; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; S7/S5 surround-view generative sensor-simulation/counterfactual-scenario watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
