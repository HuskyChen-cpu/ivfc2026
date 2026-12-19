#!/usr/bin/env python3
"""CPU-only UniCORN paper/HTML v1 + project page audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/unicorn_4d_reasoning")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("UniCORN / Unified Vision-Centric 4D Occupancy Forecasting")
    assert d["title"] == "UniCORN: Unified Vision-Centric 4D Occupancy Forecasting and ReasoNing for Autonomous Driving"
    assert d["arxiv"] == "2612.05416"
    ver = d["version"]
    assert "v1" in ver and "2026-12-03T10:20:47Z" in ver and "cs.CV" in ver
    assert "25 pages, 12 figures" in ver and "https://metarobo.github.io/UniCORN/" in ver and "no journal ref" in ver
    assert "12 numbered tables (Tables 1–8 + S1–S4)/12 numbered figures (Figures 1–5 + S1–S7)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "AAAI2027" in ver and "snapshot root 4 metadata files only" in ver
    assert d["authors"] == ["Yuxiang Yang", "Jiaru Zhong", "Huaiyuan Xu", "Junliang Chen", "Yi Wang", "Lap-Pui Chau"]
    aff = " ".join(d["affiliations"])
    assert "The Hong Kong Polytechnic University" in aff and "Corresponding authors" in aff and "@polyu.edu.hk printed" in aff
    pp = d["project_page"]
    assert "https://metarobo.github.io/UniCORN/" in pp and "HTTP 200" in pp and "AAAI2027" in pp
    assert "102,864 CoT-annotated QA pairs" in pp and "67.16% 4D perception accuracy" in pp and "29.21 inflated GMO average future IoU" in pp
    assert "Code/Data pills are aria-disabled spans with no URL" in pp and "Nerfies under CC BY-SA 4.0" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public repo/LICENSE/code/data/weights released" in d["license"]["repo"]
    assert "Nerfies under CC BY-SA 4.0" in d["license"]["repo"]
    assert "Qwen2.5-VL-7B" in d["license"]["repo"] and "nuScenes" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "ResNet-34+FPN" in deps and "Qwen2.5-VL-7B" in deps and "4 NVIDIA H20 GPUs" in deps
    assert "6x448x800" in deps and "no local GPU/CUDA/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/dataset in paper or project page" in d["weights"]["available"]
    assert "Code/Data links disabled" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "None found" in c["repo"] and "GitHub search 'UniCORN occupancy' total_count 0" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "project page HTTP 200 with disabled Code/Data pills" in cc
    assert "no public repo/dataset/weights" in cc and "no caches" in cc and "test_unicorn_4d_reasoning_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "UniCORN unifies 4D occupancy forecasting and scene reasoning inside one VLM" in pipe
    assert "six 448x800 surround-view images" in pipe and "ImageNet-pretrained ResNet-34 + FPN" in pipe
    assert "6-DOF pose estimates" in pipe and "coarse 32x32 tokens" in pipe
    assert "top-M task-relevant visual tokens" in pipe and "two cross-attention layers" in pipe and "M=625" in pipe
    assert "Qwen2.5-VL-7B backbone" in pipe and "residual top-down semantic correction" in pipe
    assert "Causal masking prevents BEV states from accessing ground-truth answers/CoT" in pipe
    assert "Stage 1 train occupancy perception" in pipe and "Stage 2 freeze perception" in pipe and "Stage 3 unified finetuning for 5 epochs" in pipe
    assert "LoRA r=16 alpha=32" in pipe and "global batch 4 on four NVIDIA H20 GPUs" in pipe
    assert "DriveReason-4D" in pipe and "102,864 QA pairs, 17,292 frames, 854" in pipe
    assert "96.73% high-quality, 95.33% unanimous" in pipe
    assert "700 train scenes/23,930 sequences; 150 eval scenes/5,119 sequences" in pipe
    assert "3 observed frames t in [-2,0] and 4 future frames t in [1,4]" in pipe and "Cam4DOcc camera-only protocol" in pipe
    ev = d["method"]["evaluation"]
    assert "Table 2 inflated GMO forecasting IoUc/IoUf/IoU~f: UniCORN 34.33/26.94/29.21" in ev
    assert "OCFNet 31.30/26.82/27.98" in ev and "BEVDet4D 31.60/27.87/26.87" in ev and "Drive-OccWorld* 29.40/28.60/28.70" in ev
    assert "fine-grained GMO: UniCORN 15.40/10.80/12.05 vs OCFNet 11.45/9.68/10.10" in ev
    assert "Table 3 fine-grained GMO+GSO: UniCORN IoUc GMO 13.92/GSO 24.42/Mean 19.17" in ev
    assert "IoUf(2s) GMO 9.56/GSO 24.61/Mean 17.09" in ev and "IoU~f GMO 10.59" in ev
    assert "+4.67 current/+3.59 future mean IoU over Drive-OccWorld" in ev
    assert "Table 4 DriveReason-4D test: UniCORN (7B) TE 71.06/SE 64.39/TC 64.86/All 67.16" in ev
    assert "BL-1 37.73/RO-L 28.05/ME-R 20.48/Beh. 64.25" in ev
    assert "Qwen2.5-VL-7B 33.68/19.83/25.92/12.90/52.12" in ev and "Qwen2.5-VL-32B 58.40" in ev
    assert "DriveLM(7B) 41.49/9.59/18.24/8.57/25.98" in ev and "Dolphins(7B) 30.73/4.55/12.83/5.70/33.07" in ev
    assert "+25.67 over DriveLM, +8.76 over Qwen2.5-VL-32B" in ev and "Beh. +10.71 over Qwen2.5-VL-32B" in ev
    assert "w/o CoT 29.05/58.34/18.26/7.73/10.90/25.22" in ev and "Full 29.21/67.16/37.73/28.05/20.48/64.25" in ev
    assert "Table 6 joint GMO+GSO Occ.-only 13.70/9.32/10.31 vs Full 13.92/9.56/10.59" in ev
    assert "Table 7 BEV tokens (225/400/500/625/900)" in ev and "Acc 59.19/58.44/63.63/67.16/61.15" in ev
    assert "Table 8 efficiency: UniCORN Unified 105.0M params/2,086 GFLOPs/3.8 FPS/0.67 s" in ev
    assert "Drive-OccWorld Cascaded 102.7M/2,653G/1.6 FPS/~4.6 s" in ev and "768 vs 1214/5667 H20 GPU-hours" in ev
    assert "Table S1 horizons 0.5/1.0/1.5/2.0 s: nuScenes UniCORN 32.05/29.50/27.86/26.84" in ev
    assert "nuScenes-Occupancy 13.65/12.17/11.38/10.80" in ev
    assert "Table S2 temporal robustness" in ev and "Table S3 IMG tokens 0/50/100/300" in ev
    assert "Table S4 VLM fine-tuning: Qwen2.5-VL zero-shot 33.68 -> w/o CoT 36.40 -> w/ CoT 38.36" in ev
    en = d["method"]["evaluation_note"]
    assert "AD 4D occupancy forecasting + VLM temporal scene reasoning" in en
    assert "not an autonomous-driving policy/planner" in en and "未实测" in en
    mr = d["metrics_results"]
    assert "DriveReason-4D 102,864 QA pairs/17,292 frames/854 scenes" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "DriveReason-4D All 67.16%" in mr["results"]
    assert "inflated GMO avg future IoU 29.21" in mr["results"]
    assert "fine-grained GMO IoUc/f/IoU~f 15.40/10.80/12.05" in mr["results"]
    assert "fine-grained GMO+GSO mean current/future IoU 19.17/17.09" in mr["results"]
    assert "efficiency 105.0M params/2,086 GFLOPs/3.8 FPS/0.67s" in mr["results"]
    lim = mr["limitations"]
    assert "Open-loop evaluation only" in lim and "closed-loop integration (e.g., CARLA) listed as future work" in lim
    assert "current forecasting horizon 2s only" in lim and "RLHF/GRPO" in lim
    assert "no public code/data/weights" in lim and "all numbers 未实测" in lim
    ca = d["code_audit"]
    rc = ca["repo_check"]
    assert "No public repo/code/weights found" in rc and "aria-disabled" in rc and "total_count 0" in rc
    assert "25 pages, 12 figures (12 numbered tables/12 numbered figures)" in rc
    assert "root 4 metadata files" in ca["contents"] and "no code/" in ca["contents"] and "no weights/checkpoints/dataset" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "no GPU/H20/CUDA/CARLA" in tr and "no caches" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "Nerfies under CC BY-SA 4.0 (website only)" in ln
    assert "no repo/code/data/weights released" in ln and "Qwen2.5-VL-7B" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Unified VLM for AD 4D occupancy forecasting + temporal scene reasoning" in comp["blockers"][0]
    assert "No public code/repo/LICENSE/data/weights" in comp["blockers"][1]
    assert "Open-loop evaluation only; CARLA closed-loop integration explicitly future work" in comp["blockers"][2]
    assert "Not fixed-rig 6V+5-radar" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "AD 4D occupancy forecasting + temporal VLM reasoning benchmark/coupling design" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.05416v1" and audit["paper_date"] == "2026-12-03"
    assert audit["paper_tables"] == 12 and audit["paper_figures"] == 12
    assert audit["paper_html_tables"] == 12 and audit["paper_html_figures"] == 12
    assert audit["paper_main_tables"] == 8 and audit["paper_supp_tables"] == 4
    assert audit["paper_main_figures"] == 5 and audit["paper_supp_figures"] == 7
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "25 pages, 12 figures" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "project page displays AAAI2027" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "The Hong Kong Polytechnic University" in aa and "Corresponding authors" in aa and "@polyu.edu.hk printed" in aa
    assert "https://metarobo.github.io/UniCORN/" in audit["project_page"] and "aria-disabled" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public repo/code/data/weights" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "No public repo/LICENSE/code/data/weights" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "12 numbered tables/12 numbered figures" in lc
    assert "test_unicorn_4d_reasoning_contract.py passes" in lc
    assert "2612.05416v1" in abstract and "2612.05416v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: UniCORN paper/HTML v1 + project page audit contract check (CPU only).")
    print("  arXiv 2612.05416v1 (2026-12-03, cs.CV, 25 pages/12 figures, HTML 12 numbered tables (8+S1–S4)/12 numbered figures (5+S1–S7), paper arXiv nonexclusive-distrib 1.0; PolyU EEE; project page displays AAAI2027); no public repo/code/data/weights; Code/Data pills aria-disabled; snapshot root 4 metadata files only")
    print("  study (未实测): unified VLM ResNet-34+FPN + semantic-guided BEV tokens M=625 + Qwen2.5-VL-7B; DriveReason-4D 102,864 QA/17,292 frames/854 scenes; DriveReason-4D All 67.16% vs Qwen2.5-VL-32B 58.40/DriveLM 41.49; inflated GMO avg future IoU 29.21; fine-grained GMO+GSO mean current/future IoU 19.17/17.09; 105.0M params/2,086G/3.8 FPS/0.67s; open-loop only")
    print("  CPU-only audit: no code to execute; project page HTTP 200 with disabled Code/Data pills; no public repo/dataset/weights; NOT run GPU/H20/CUDA/CARLA; no caches; licenses paper arXiv nonexclusive-distrib 1.0 + website template CC BY-SA 4.0; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for AD 4D occupancy/VLM reasoning benchmark; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
