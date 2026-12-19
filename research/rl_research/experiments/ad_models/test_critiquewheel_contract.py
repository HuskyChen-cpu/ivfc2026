#!/usr/bin/env python3
"""CPU-only CritiqueWheel paper/HTML v1/author-page release metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/critiquewheel")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("CritiqueWheel")
    assert d["title"] == "Learning from Failures via Privileged Self-Distillation in VLAs for Autonomous Driving"
    assert d["arxiv"] == "2612.02720"
    assert "v1" in d["version"] and "2026-12-01" in d["version"] and "cs.AI" in d["version"]
    assert "cs.CV/cs.RO" in d["version"] and "HTML 7 figures/5 tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "no public code/weights/dedicated project repo" in d["version"]
    assert len(d["authors"]) == 7
    assert d["authors"] == ["Milan Ganai", "Brett Barkley", "Katie Luo", "Dragomir Anguelov", "Mingxing Tan", "Payam Nikdel", "Kaylee Burns"]
    aff = " ".join(d["affiliations"])
    assert "Stanford University" in aff and "University of Texas at Austin" in aff and "Waymo LLC" in aff and "work done at Waymo" in aff
    assert d["project_page"].startswith("https://milanganai.github.io") and "no dedicated project page/code" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"] and "creativecommons.org/licenses/by/4.0/" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public implementation code/weights/dedicated project repo" in lic
    assert "GitHub exact-title search 0" in lic and "unrelated short-fiction critique web apps" in lic
    deps = d["license"]["deps"]
    assert "Qwen3-VL-2B-Instruct" in deps and "Gemma-4-E2B-Instruct" in deps and "Qwen3-VL-4B-Instruct" in deps
    assert "WOD-E2E" in deps and "NAVSIM" in deps and "not downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code/data released" in d["weights"]["available"]
    assert d["code_audit"]["contents"].startswith("Snapshot 4 metadata files only")
    assert audit["arxiv"] == "2612.02720v1" and audit["paper_date"] == "2026-12-01"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 7
    assert audit["paper_html_tables"] == 5 and audit["paper_html_figures"] == 7
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] == d["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public implementation code/weights/dedicated project repo" in audit["repo_status"]
    assert "GitHub exact-title search total_count 0" in audit["repo_status"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "no code/ or cpu_check_output.txt" in d["code_audit"]["contents"]
    assert "2612.02720v1" in source and "2612.02720" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    mr = d["metrics_results"]
    assert "WOD-E2E" in mr["dataset"] and "NAVSIM v1" in mr["dataset"] and "NAVSIM-v2" in mr["dataset"]
    assert "2.5m" in mr["dataset"] and "PDMS<=85" in mr["dataset"] and "EPDMS<=80" in mr["dataset"]
    t1 = mr["table1_wode2e"]
    assert "HMVLM 3.07/7.74" in t1 and "AutoVLA 2.96/7.56" in t1 and "Gemma-4 VL 2B VLA 2.55/7.97" in t1
    assert "Continued SFT (compute matched) 2.64/7.92" in t1
    assert "Privileged SD (ours) 2.48/7.99" in t1
    assert "Privileged SD w/IB (ours) 2.42/8.11" in t1
    t2 = mr["table2_privileged_context"]
    assert "Unprivileged self-distillation 3.08/7.72/7.96" in t2
    assert "Failed trajectory 3.03/7.61/7.98" in t2
    assert "Future-trajectory description 3.05/7.63/8.00" in t2
    assert "Failed trajectory + critique 2.95/7.38/8.06" in t2
    t3 = mr["table3_distillation"]
    assert "no IB KD Fwd 3.05/7.63/8.00" in t3 and "no IB OPSD Rev 2.99/7.57/7.97" in t3
    assert "IB KD Fwd 2.95/7.38/8.06" in t3 and "IB OPSD Rev 3.04/7.67/7.99" in t3
    t4 = mr["table4_navsim"]
    assert "Qwen3-VL-2B VLA 86.1" in t4 and "Privileged SD w/IB 87.0" in t4
    assert "Gemma-4-E2B VLA 84.6" in t4 and "Privileged SD w/IB 86.7" in t4
    assert "four cycles" in t4 and "largest gains early" in t4 and "plateaus earlier" in t4
    t5 = mr["table5_navsim_v2"]
    assert "base VLA EPDMS 87.8; Continued SFT 87.9; Privileged SD 88.0; Privileged SD w/IB 90.4" in t5
    assert "NC98.8/DAC98.4/DDC99.6/TLC99.8/EP86.1/TTC98.0/LK97.6/HC98.4/EC87.8" in t5
    assert "SimWAM 90.2" in t5 and "DriveFuture 89.9" in t5
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "empirical mechanism" in lim
    assert "ground-truth trajectories" in lim and "offline training supervision" in lim
    assert "4 cycles only" in lim and "open-loop/pseudo-closed-loop" in lim
    assert "CARLA0.9.16/B2D0.0.4/fixed-rig6V" in lim
    pipe = d["method"]["pipeline"]
    assert "privileged context z=(failed trajectory, critique)" in pipe
    assert "beta=10" in pipe and "beta=0.1" in pipe and "forward-KL KD" in pipe
    assert "four iterative cycles" in pipe and "Deployment student requires no privileged inputs/critique" in pipe

    ca = d["code_audit"]
    assert "No public implementation code/weights/dedicated project repository found" in ca["repo_check"]
    assert "GitHub exact-title search" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files only" in ca["contents"]
    assert "CC BY 4.0" in ca["license_note"] and "no code/weights/dataset released" in ca["license_note"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public implementation code/weights" in comp["blockers"][0]
    assert "Qwen3-VL-2B-Instruct" in comp["blockers"][1] and "WOD-E2E/NAVSIM" in comp["blockers"][1]
    assert "ground-truth trajectories" in comp["blockers"][2] and "empirical" in comp["blockers"][2]
    assert "CARLA0.9.16/B2D0.0.4" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: CritiqueWheel paper/HTML v1/author-page release metadata contract check (CPU only).")
    print("  arXiv 2612.02720v1 (2026-12-01, cs.AI+cs.CV/cs.RO, no comments/journal ref, HTML 7 figures/5 tables, PDF not downloaded, paper CC BY 4.0; 7 authors Milan Ganai/Brett Barkley/Katie Luo/Dragomir Anguelov/Mingxing Tan/Payam Nikdel/Kaylee Burns; Stanford CS/UT Austin ECE/Waymo LLC; first two work done at Waymo; author page https://milanganai.github.io lists paper only; no dedicated project page)")
    print("  release: no public implementation code/weights/checkpoints/dedicated project repo; arXiv/HTML no code link; GitHub exact-title search 0 (search CritiqueWheel only 2 unrelated short-fiction web apps); snapshot 4 metadata files only (no code/ or cpu_check_output.txt); no weights/data/PDF downloaded; external Qwen3-VL-2B-Instruct/Gemma-4-E2B-Instruct/Qwen3-VL-4B-Instruct/WOD-E2E/NAVSIM not downloaded")
    print("  method: mine base VLA trajectory failures (ADE>mean threshold; WOD-E2E 2.5m, NAVSIM v1 PDMS<=85, NAVSIM v2 EPDMS<=80) -> base VLM textual critique from scene+failed trajectory+GT trajectory projected to image -> same-capacity privileged teacher with failed trajectory+critique context -> privileged information bottleneck KL to frozen unprivileged base VLA (beta=10 WOD-E2E Tables II/III, beta=0.1 NAVSIM Tables IV/V) -> independent same-capacity unprivileged student trained on hard examples via forward-KL KD + easy examples standard supervision; no privileged inputs at deployment; 4 iterative failure-mining/distillation cycles")
    print("  results (paper HTML v1, 未实测): Table I WOD-E2E test ADE/RFS HMVLM3.07/7.74, AutoVLA2.96/7.56, Poutine2.74/7.99, Qwen-Driving reasoning2.65/7.78 RL2.67/7.91, MindVLA-U1 2.67/7.77 RL2.66/7.87, Gemma-4 VL2B2.55/7.97, Continued SFT2.64/7.92, Reasoning about Critique2.52/7.97, Privileged SD2.48/7.99, Privileged SD w/IB2.42/8.11; Table II WOD val ADE/FDE/RFS Unprivileged SD3.08/7.72/7.96, Failed trajectory3.03/7.61/7.98, Future desc3.05/7.63/8.00, Failed+critique2.95/7.38/8.06; Table III held-out N=479 no-IB KD Fwd3.05/7.63/8.00 vs IB KD Fwd2.95/7.38/8.06; Table IV NAVSIM PDMS Qwen3-VL-2B 86.1->SFT86.6->SD86.8->wIB87.0, Gemma-4-E2B 84.6->84.9->85.8->86.7; Table V NAVSIM-v2 Qwen3-VL-4B base87.8/SFT87.9/SD88.0/wIB90.4 (NC98.8/DAC98.4/DDC99.6/TLC99.8/EP86.1/TTC98.0/LK97.6/HC98.4/EC87.8); four cycles improve PDMS with diminishing returns, bottleneck strongest, SFT plateaus earlier")
    print("  caveats: no code/weights/data; critiques rely on ground-truth trajectories (offline training supervision only, not deployable safety signal); failure mining depends on base policy/hard threshold; privilege bottleneck empirical not formal; only 4 iterative cycles, online re-mining/longer horizon open; open-loop/pseudo-closed-loop WOD-E2E/NAVSIM do not establish real-world safety/robustness/deployment readiness; requires VLA backbones/WOD-E2E/NAVSIM/GPU training; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 driving VLA failure correction/privileged self-distillation watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
