#!/usr/bin/env python3
"""CPU-only Pelican-Sim 2.0 paper/HTML v1/repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pelican_sim2")
SHA = "8f14ff3a911aa6e08b5da4486fc1c73bdf3d5bc5"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Pelican-Sim 2.0 / A Unified World Model Simulator for Open-World Embodied Interaction")
    assert d["title"] == "Pelican-Sim 2.0: A Unified World Model Simulator for Open-World Embodied Interaction"
    assert d["arxiv"] == "2612.28983"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO" in ver and "cs.CV" in ver
    assert "Project page: this https URL" in ver and "no journal ref" in ver
    assert "HTML 6 tables/2 figures" in ver and "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "Open-X-Humanoid/Pelican-Sim2.0" in ver and "Apache-2.0" in ver
    assert "README/assets only" in ver and "snapshot 4 metadata files only" in ver
    assert len(d["authors"]) == 17 and d["authors"][0] == "Shilong Zou" and d["authors"][-1] == "Xiaozhu Ju"
    aff = " ".join(d["affiliations"])
    assert "Beijing Innovation Center of Humanoid Robotics (X-Humanoid)" in aff
    assert "jack.zou@x-humanoid.com" in aff and "jason.ju@x-humanoid.com" in aff
    pp = d["project_page"]
    assert "https://zoushilong1024.github.io/Pelican-Sim2.0/" in pp and "HTTP 200" in pp
    assert "Open-X-Humanoid/Pelican-Sim2.0" in pp and "Apache-2.0" in pp
    assert "15 entries" in pp and "11 images" in pp and "no training/eval code" in pp
    assert "huggingface.co/ShilongZou/Pelican-Sim2.0" in pp and "not downloaded" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "README + 11 PNG assets only" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Cosmos-Predict2.5" in deps and "Waymo Open Dataset for End-to-End Driving" in deps
    assert "local host lacks GPU/CUDA/Cosmos/robotics simulators/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights in GitHub repo" in d["weights"]["available"] and "unreachable" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False
    assert c["repo"] == "https://github.com/Open-X-Humanoid/Pelican-Sim2.0" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "Apache-2.0" in rs and "10 commits" in rs and "no training/eval code/weights" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "4 metadata files only" in cc and "repo has no code to run" in cc
    assert "no GPU/CUDA/Cosmos/robotics simulator/Waymo/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28983v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 6 and audit["paper_figures"] == 2
    assert audit["paper_html_tables"] == 6 and audit["paper_html_figures"] == 2
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Project page: this https URL" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "X-Humanoid" in " ".join(audit["affiliations"])
    assert "https://zoushilong1024.github.io/Pelican-Sim2.0/" in audit["project_page"]
    assert audit["repo_link"] == "https://github.com/Open-X-Humanoid/Pelican-Sim2.0" and audit["repo_verified"] is True
    assert audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "Apache-2.0" in rs2 and SHA in rs2 and "10 commits" in rs2
    assert "no training/eval code/weights" in rs2 and "HF model link" in rs2
    assert "Apache-2.0" in audit["repo_license"] and "Waymo" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "repo README/assets only" in lc
    assert "no caches" in lc and "test_pelican_sim2_contract.py passes" in lc
    assert "2612.28983v1" in source and "2612.28983" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "unified world-model simulator" in pipe
    assert "waypoint action video W" in pipe and "manipulation action video M" in pipe
    assert "Cosmos-Predict2.5" in pipe and "Mixture-of-Transformers" in pipe
    assert "task-masked joint self-attention" in pipe
    assert "Three-stage cross-domain training" in pipe
    assert "Waymo Open Dataset for End-to-End Driving" in pipe
    assert "Agentic Keyframe Memory (AKM)" in pipe
    ev = d["method"]["evaluation"]
    assert "WorldOracle" in ev and "HTEWorld" in ev and "WorldSimProbe" in ev and "TriWorldBench" in ev
    assert "no AD-specific closed-loop/CARLA benchmark or metrics" in ev

    mr = d["metrics_results"]
    assert "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t3 = mr["table3_worldoracle"]
    assert "Pelican 83.76/68.26/84.18/78.73 (+5.53" in t3
    assert "77.94/62.22/79.28/73.14 (+10.53" in t3
    assert "68.91/60.12/80.20/69.74 (+7.17" in t3
    assert "82.49/71.43/81.44/78.45 (+9.24" in t3 and "63.56/56.45/71.19/63.74 (+9.01" in t3
    t4 = mr["table4_hteworld"]
    assert "EWMScore 64.50 vs WEM (Wan2.2) 61.48 (+3.02)" in t4 and "leads 15/16 metrics" in t4
    assert "60.54->64.50" in t4
    t5 = mr["table5_worldsimprobe"]
    assert "36.90/79.30/76.67/56.63/62.38" in t5 and "LingBot-VA 48.00/62.20/64.40/53.40/57.00" in t5
    t6 = mr["table6_triworldbench"]
    assert "87.68*/87.65*/59.23/49.62/64.25/37.25/69.66" in t6
    assert "first among 79 submissions" in t6 and "14th overall" in t6
    lim = mr["limitations"]
    assert "does not enforce exact physical state transitions" in lim
    assert "separate mapping to feasible robot commands" in lim and "no AD-specific benchmark/metrics" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "Open-X-Humanoid/Pelican-Sim2.0 verified Apache-2.0" in ca["repo_check"]
    assert "no training/eval code/weights" in ca["repo_check"] and "network unreachable" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "repo has no code to run" in tr
    assert "no GPU/CUDA/Cosmos/robotics simulator/Waymo/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "GitHub repo Apache-2.0" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "GitHub repo contains README/assets only" in comp["blockers"][0]
    assert "General embodied world-model simulator" in comp["blockers"][1]
    assert "Requires Cosmos-Predict2.5" in comp["blockers"][2]
    assert "Learned visual simulator does not enforce exact physical transitions" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Pelican-Sim 2.0 paper/HTML v1/repo audit contract check (CPU only).")
    print("  arXiv 2612.28983v1 (2026-12-17, cs.RO+cs.CV, comments Project page, HTML 6 tables/2 figures, paper arXiv nonexclusive-distrib 1.0; 17 authors X-Humanoid; GitHub Open-X-Humanoid/Pelican-Sim2.0 Apache-2.0 commit 8f14ff3a911a README/assets only; HF unreachable; snapshot 4 metadata files only)")
    print("  method: composable waypoint/manipulation visual action videos; Tri-stream DiT (RGB Cosmos-Predict2.5 + waypoint/manipulation experts, task-masked attention); 3-stage progressive training; AKM; Waymo driving trajectories only training data")
    print("  results (未实测): WorldOracle 5 settings SV 78.73/73.14/69.74/78.45/63.74 (+5.53–10.53); HTEWorld EWMScore 64.50 vs WEM 61.48 (leads 15/16); WorldSimProbe RoboTwin 62.38 vs LingBot-VA 57.00; TriWorldBench TWB 69.66, tri-view 87.68/task alignment 87.65 first among 79; no AD-specific benchmark")
    print("  caveats: no code/weights in repo, HF unreachable, benchmarks embodied/multi-view not AD/CARLA; learned simulator no physical/collision guarantee; S7/S5 embodied world-model simulator watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
