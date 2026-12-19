#!/usr/bin/env python3
"""CPU-only LITE (Learning to Intervene) paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lite")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("LITE (Learning to Intervene: Execution-Grounded Policies for Counterfactual Traffic Video Editing")
    assert d["title"] == "Learning to Intervene: Execution-Grounded Policies for Counterfactual Traffic Video Editing"
    assert d["arxiv"] == "2612.10094"
    ver = d["version"]
    assert "v1" in ver and "2026-12-06" in ver and "cs.CV" in ver
    assert "28 pages, 10 figures" in ver and "no journal ref" in ver
    assert "HTML 11 tables/10 figures" in ver
    assert "main Tables 1-3; main Figures 1-2; supplementary Tables 1-8 / Figures 1-8" in ver
    assert "paper CC BY 4.0" in ver
    assert "no own project/code/weights/data URL or external repo link" in ver
    assert "GitHub searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Yu Jiang", "Xiangyu Li", "Yunpeng Bai", "Zhaomiao Guo", "Qixing Huang"]
    assert d["affiliations"] == ["The University of Texas at Austin"]
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp and "no external repo link" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public LITE code/weights/data repo or LICENSE found" in lic
    assert "nuScenes" in lic and "Qwen3.8-27B" in lic and "Wan2.1 VACE-14B" in lic and "GPT-6-Astra" in lic
    deps = d["license"]["deps"]
    assert "No LITE code/requirements/weights released" in deps
    assert "QLoRA 4-bit NF4" in deps and "8xH100" in deps and "16xH100" in deps and "local host lacks GPU/CUDA/nuScenes" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public LITE weights/checkpoints or code found" in w
    assert "Qwen3.8-27B/Wan2.1 VACE-14B/GPT-6-Astra" in w and "not downloaded/not verified" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public LITE code/weights/data repo found" in rs
    assert "no own project/code/dataset/weights URL" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no nuScenes/Qwen3.8-27B/Wan2.1 VACE-14B/GPT-6-Astra/H100/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.10094v1" and audit["paper_date"] == "2026-12-06"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 10
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 10
    assert audit["paper_license"] == "CC BY 4.0"
    assert "28 pages, 10 figures" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Texas at Austin" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public LITE code/weights/data repo or project page found" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "CC BY 4.0" in audit["repo_license"] and "Qwen3.8-27B/Wan2.1 VACE-14B" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_lite_contract.py passes" in lc
    assert "2612.10094v1" in source and "2612.10094" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "LITE separates deciding how traffic responds" in pipe
    assert "Qwen3.8-27B" in pipe and "rank-64 LoRA" in pipe and "QLoRA 4-bit NF4" in pipe
    assert "explicit trajectory solver" in pipe and "preserves unaffected recorded trajectories" in pipe
    assert "GPT-6-Astra reviewer" in pipe and "13 criteria" in pipe
    assert "400 accepted tasks from 290 scenes" in pipe and "2,859 supervised decisions" in pipe
    assert "100 tasks across 91 scenes" in pipe and "50 updates / 6,400 rollouts" in pipe
    assert "GRPO via VeRL/SGLang" in pipe and "8xH100" in pipe
    assert "metric Gaussian scene" in pipe and "Wan2.1 VACE-14B" in pipe and "116.1M trainable" in pipe and "20,000 steps" in pipe
    ev = d["method"]["evaluation"]
    assert "nuScenes only" in ev and "120 scene-instruction pairs" in ev
    assert "40 object additions, 40 removals, 40 route changes" in ev
    assert "FID, CLIP-IQA+, MUSIQ, FVD" in ev and "WorldScore-3D" in ev

    mr = d["metrics_results"]
    assert "nuScenes only" in mr["dataset"] and "120 held-out scene-instruction pairs" in mr["dataset"]
    assert "no CARLA/closed-loop/other sensors" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_trajectory_intervention"]
    assert "Qwen Base @1 71.83/71.67/0/0/1.91/19.06/1.00x" in t1
    assert "Qwen SFT @1 79.08/86.67/1.67/0/1.78/18.07/0.60x" in t1
    assert "Qwen SFT+RL @1 83.27/90.83/0/0/1.77/15.85/0.50x" in t1
    assert "(@3 alignment 87.76)" in t1 and "Teacher 92.56/97.50/2.50/0.00/1.84/16.92" in t1
    assert "CTG++ 58.89/25.00/34.17/30.83/1.64" in t1 and "ChatSim 67.47/7.50/26.67/5.00/1.33" in t1
    assert "1.16x alignment, 1.27x human success, 0.83x avg rounds" in t1
    assert "0.88x rounds, 0.83x tokens" in t1 and "2.5%->0%" in t1
    t2 = mr["table2_video_synthesis"]
    assert "ChatSim 43.73/.4557/50.99/486.1/.9358/.2698/.1547/.8520/27.33/1.4" in t2
    assert "SPVC 28.37/.4872/54.32/543.4/.9527/.2537/.0899/.8683/37.15/9.3" in t2
    assert "Ours 31.50/.5455/57.32/480.6/.9427/.2408/.1735/.8481/38.02/5.4" in t2
    assert "TrajectoryCrafter+DriveEditor 32.69/.4035/42.28/470.5/.9447/.2548/.1060/.8257/14.75/4.3" in t2
    assert "SPVC lower FID 28.37 and higher BAS .8683" in t2 and "TrajectoryCrafter lower FVD 470.5" in t2
    t3 = mr["table3_end_to_end"]
    assert "ChatSim .4875/52.48/.9413/37.10 / 2/40,9/40,0/40,11/120" in t3
    assert "Bernini .4812/53.51/.9415/33.97 / 12/40,13/40,1/40,26/120" in t3
    assert "Ours .4853/54.01/.9458/37.48 / 28/40,17/40,27/40,72/120" in t3
    assert "2.77x strongest baseline 26/120" in t3 and "route change 27/40 vs 1/40" in t3
    t6 = mr["table6_additional"]
    assert "Ours 4.29/87.32/.06474/.04087/3.206/4.17/7.89" in t6
    assert "SPVC 3.74/80.18/.05472/.03527/6.330/5.28/10.24" in t6
    t7 = mr["table7_ablation"]
    assert "w/o Both FID +2.89/FVD +77.2/MAD +.0156/NTA-IoU -.0159/DINO +.01010/BAS -.0094" in t7
    assert "w/o Multi-view FID -.59/FVD +74.8" in t7
    assert "w/o Camera Lattice FID +2.14/FVD +2.2" in t7
    t8 = mr["table8_video_quality"]
    assert "Ours 4.64/82.55/.08236" in t8 and "ChatSim 3.52/77.44/.02073" in t8
    lim = mr["limitations"]
    assert "incomplete Gaussian reconstruction" in lim and "imperfect semantic assessment" in lim
    assert "reviewer external API calls dominate rollout latency" in lim
    assert "drift under large viewpoint changes" in lim and "nighttime reconstruction failure" in lim
    assert "nuScenes only" in lim and "no code/weights/data" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public LITE code/weights/data repo or project page found" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"] and "snapshot 4 metadata files only" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no nuScenes/Qwen3.8-27B/Wan2.1 VACE-14B/GPT-6-Astra/H100/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no LITE code/weights LICENSE" in ln
    assert "nuScenes/Qwen3.8-27B/Wan2.1 VACE-14B/GPT-6-Astra" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public LITE code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "nuScenes offline counterfactual traffic video editing only" in comp["blockers"][1]
    assert "Requires Qwen3.8-27B, Wan2.1 VACE-14B, GPT-6-Astra" in comp["blockers"][2]
    assert "Reviewer API latency dominates" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: LITE (Learning to Intervene) paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.10094v1 (2026-12-06, cs.CV, comments 28 pages/10 figures, HTML main 3 tables+supp 8 / main 2 figures+supp 8, paper CC BY 4.0; 5 authors UT Austin; no own code/weights/data URL, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: LITE separates deciding traffic response (Qwen3.8-27B QLoRA controller with evidence/intervention/assessment tools + GPT-6-Astra reviewer 13 criteria + explicit trajectory solver propagating constraints) from rendering (metric Gaussian scene + Wan2.1 VACE-14B geometry/appearance-conditioned diffusion, 116.1M trainable); 400 SFT tasks/290 scenes + 100 RL tasks/91 scenes GRPO 50 updates/6,400 rollouts; nuScenes 120 held-out (40 add/40 del/40 route)")
    print("  results (未实测): Table 1 Qwen SFT+RL @1 alignment 83.27%/success 90.83%/CR 0%/OR 0%/rounds 15.85/tokens 0.50x (@3 87.76) vs base 71.83/71.67/19.06/1.00x, SFT 79.08/86.67/18.07/0.60x; Table 2 Ours FID 31.50/CLIP-IQA+ .5455/MUSIQ 57.32/FVD 480.6/WorldScore-3D 38.02/runtime 5.4 min; Table 3 end-to-end success 72/120 (28/40 add,17/40 del,27/40 route) vs ChatSim 11/120, JoyAI 17/120, Bernini 26/120 (2.77x)")
    print("  caveats: incomplete Gaussian reconstruction, reviewer API latency dominates, viewpoint drift, visually/planning failures (nighttime/context/layout), nuScenes only; no code/weights/data; S7/S5 counterfactual traffic video editing/execution-grounded VLM policy/trajectory solver/geometry-conditioned diffusion watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
