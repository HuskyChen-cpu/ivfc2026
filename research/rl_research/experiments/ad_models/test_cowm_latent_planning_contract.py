#!/usr/bin/env python3
"""CPU-only CoWM latent planning paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/cowm_latent_planning")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("CoWM: Budget-Adaptive Latent Planning with Action-Coherent World Model")
    assert d["title"] == "CoWM: Budget-Adaptive Latent Planning with Action-Coherent World Model"
    assert d["arxiv"] == "2612.28519"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO primary + cs.CV + cs.LG" in ver
    assert "23 pages, 9 figures, including supplementary material" in ver
    assert "no journal ref" in ver and "HTML 17 tables/9 figures (Tables 1-17; Figures 1-9)" in ver
    assert "CC BY 4.0" in ver and "total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Xin Wen", "Jiahua Ma", "Wangxin Liu", "Ruimao Zhang"]
    aff = " ".join(d["affiliations"])
    assert "Sun Yat-sen University" in aff and "Sunnymist World" in aff
    assert "Equal contribution" in aff and "no author emails" in aff and "OpenAI Codex/ChatGPT/GPT Image" in aff
    pp = d["project_page"]
    assert "No own project/code/weights/data URL" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp and "baseline Sub-JEPA, not CoWM" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "TwoRoom, PushT, Reacher, OGBench Cube-Single" in deps and "10.65M max system parameters" in deps
    assert "10.67M on extended tasks" in deps and "Jetson Orin Nano and Raspberry Pi 5 CPU" in deps
    assert "no GPU/CUDA/Jetson/Raspberry Pi/CARLA run" in deps and "no weights/data downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public CoWM weights/checkpoints/code found" in w and "baseline Sub-JEPA only" in w
    c = d["code"]
    assert c["available"] is False and c["verified"] is False
    assert c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/weights/data repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "no code available to run" in cc
    assert "no TwoRoom/PushT/Reacher/OGBench/FetchSlide simulation, PyTorch, RTX 4090/3060, Jetson Orin Nano, Raspberry Pi 5 or CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28519v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 17 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 17 and audit["paper_html_figures"] == 9
    assert audit["paper_license"] == "CC BY 4.0"
    assert "23 pages, 9 figures, including supplementary material" in audit["paper_comments"]
    assert "cs.RO primary + cs.CV + cs.LG" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Sun Yat-sen University" in aa and "Sunnymist World" in aa
    assert "Equal contribution Xin Wen/Jiahua Ma" in aa and "no emails" in aa
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (17 tables/9 figures)" in lc
    assert "no TwoRoom/PushT/Reacher/OGBench/FetchSlide/PyTorch/RTX 4090/3060/Jetson Orin Nano/Raspberry Pi 5/CARLA run" in lc
    assert "no caches" in lc and "test_cowm_latent_planning_contract.py passes" in lc
    assert "2612.28519v1" in source and "2612.28519" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "CC BY 4.0" in abstract and "CC BY 4.0" in source

    pipe = d["method"]["pipeline"]
    assert "Goal-conditioned latent planning" in pipe and "shared 6-layer DiT backbone" in pipe
    assert "Action Head G_theta" in pipe and "action-conditioned Latent Head F_theta" in pipe
    assert "bidirectional attention over noisy action tokens" in pipe
    assert "predicts future latents zhat_{1:H}" in pipe and "no autoregressive rollout" in pipe
    assert "action-input coupling with stop-gradient" in pipe
    assert "L = L_act + lambda_fut*L_fut + lambda_reg*L_SIGReg" in pipe
    assert "lambda_fut=1, lambda_reg=0.09" in pipe and "SIGReg" in pipe
    assert "10.65M max parameters" in pipe and "10.67M" in pipe
    assert "CoWM-Prediction (N=1, K=0" in pipe and "CoWM-Selection (N>1, K=0" in pipe
    assert "CoWM-Refinement (N>1, K>0" in pipe and "T(S,N,K)" in pipe
    ev = d["method"]["evaluation"]
    assert "Eight visual-control simulation tasks" in ev and "TwoRoom, PushT, Reacher, OGBench Cube-Single" in ev
    assert "OGBench Scene, Finger Turn hard, OGBench Cube-Double, FetchSlide" in ev
    assert "CoWM-Selection 98.25+/-0.42" in ev and "CoWM-Refinement 98.67+/-0.93" in ev and "10.65M" in ev
    assert "CoWM-Prediction 59.00+/-3.39, CoWM-Selection 64.92+/-2.89, CoWM-Refinement 65.67+/-2.56" in ev
    assert "Scene Prediction 64.00% vs strongest baseline 18.33%" in ev
    assert "CoWM-Prediction 4.33/16.65/37.87/338.12" in ev and "Selection 5.67/18.53/65.16/739.73" in ev
    assert "Refinement 8.98/25.89/101.20/822.68" in ev and "LeFlow 16.26/58.13/351.48/6,830.68" in ev
    assert "91.93-346.38x faster than LeWM and 3.49-20.20x faster than LeFlow" in ev
    assert "70.25-170.65x over LeWM and 2.87-9.23x over LeFlow" in ev
    assert "Prediction peaks at S=2" in ev and "N=32->128 +0.31 points" in ev
    assert "MAPE 0.42% RTX 4090 / 2.72% Orin Nano" in ev
    assert "290.99 ms (88% of 331.89 ms)" in ev and "OpenVINO FP16" in ev and "XNNPACK W8A8 reduces mean success by 1.84 points" in ev
    en = d["method"]["evaluation_note"]
    assert "Visual-control latent world-model planning research" in en
    assert "not an autonomous-driving policy, planner or CARLA/fixed-rig 6V/S5/LEAD model/teacher" in en
    assert "no CARLA/AD evaluation" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "8 visual-control simulation tasks" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    assert "CoWM-Selection 10.65/98.25+/-0.42" in mr["table1_standard"]
    assert "CoWM-Refinement 10.65/98.67+/-0.93" in mr["table1_standard"]
    assert "CoWM-Refinement 10.67/65.67+/-2.56" in mr["table1_extended"]
    assert "CoWM-Prediction 4.33/16.65/37.87/338.12" in mr["table2_latency"]
    assert "LeWM 398.01/1,951.54/11,120.44/117,115.54" in mr["table2_latency"]
    assert "Prediction peaks at S=2" in mr["ablations_budget"] and "MAPE 0.42% RTX 4090/2.72% Orin Nano" in mr["ablations_budget"]
    lim = mr["limitations"]
    assert "Simulation-only visual-control tasks" in lim and "visual encoder is main Raspberry Pi 5 bottleneck" in lim
    assert "CoWM weights/code not released" in lim and "no AD/CARLA/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "17 tables/9 figures" in tr and "no code available to execute" in tr
    assert "no TwoRoom/PushT/Reacher/OGBench/FetchSlide/PyTorch/RTX/Jetson/Raspberry Pi/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Visual-control latent world-model planning research" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "No public CoWM code/weights/data" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16, Bench2Drive, fixed-rig 6V or S5 work-zone evaluation" in comp["blockers"][2]
    assert "Simulation-only 8 tasks" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "latent world-model planning ideas" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: CoWM paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.28519v1 (2026-12-17, cs.RO+cs.CV+cs.LG, comments 23 pages/9 figures incl supplementary, HTML 17 tables/9 figures, paper CC BY 4.0; Sun Yat-sen University/Sunnymist World; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: shared 6-layer DiT Action Head (flow matching S steps) + action-conditioned Latent Head (parallel future prediction, no autoregressive rollout); SIGReg; 10.65M params; Prediction/Selection/Refinement with one checkpoint per task and per-platform latency model T(S,N,K)")
    print("  results (未实测): standard 4 tasks CoWM 94.08/98.25/98.67% (10.65M) vs LeFlow 96.25% (32.18M) and LeWM 77.08%; extended 4 tasks 59.00/64.92/65.67% vs LeFlow 48.50% and LeWM 13.42%; latency Prediction 4.33/16.65/37.87/338.12 ms and Selection 5.67/18.53/65.16/739.73 ms on RTX4090/3060/OrinNano/Pi5; speedups 91.93-346.38x/3.49-20.20x (Prediction) and 70.25-170.65x/2.87-9.23x (Selection) over LeWM/LeFlow; Pi5 ViT encoder 290.99/331.89 ms (88%)")
    print("  caveats: simulation-only 8 visual-control tasks, per-task checkpoints, no AD/CARLA/fixed-rig6V/S5/LEAD; no code/weights/data; no GPU/Jetson/Raspberry Pi/CARLA run; watchlist only for latent world-model planning; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
