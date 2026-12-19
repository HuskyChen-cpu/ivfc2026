#!/usr/bin/env python3
"""CPU-only Incomplete-Map Navigation LVLM paper HTML + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/incomplete_map_nav")
SHA = "3524b68b83a4031f5fcd016995c6003417cb1292"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Incomplete-Map Navigation with LVLM / When Maps Are Incomplete")
    assert d["title"] == "When Maps Are Incomplete: Evaluating Vision-Language-Guided Navigation Against Nav2"
    assert d["arxiv"] == "2612.29172"
    ver = d["version"]
    assert "v1" in ver and "8 Oct 2026" in ver and "cs.RO primary + cs.AI + cs.ML" in ver
    assert "6 pages, 8 figures, 1 table" in ver and "ICMLA 2026" in ver
    assert "Code and simulation assets: this https URL" in ver and "no journal ref" in ver
    assert "HTML 8 figures/1 table" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "bfitz-research/incomplete-map-navigation-lvlm" in ver and "BSD-3-Clause" in ver and SHA in ver
    assert "root 6 + code/ 72 files/395,407B" in ver
    assert d["authors"] == ["Brian Fitzpatrick", "Noorbakhsh Amiri Golilarz", "Soroush Korivand"]
    aff = " ".join(d["affiliations"])
    assert "Mississippi State University" in aff and "The University of Alabama" in aff
    assert "bnf159@msstate.edu" in aff and "skorivand@me.msstate.edu" in aff
    pp = d["project_page"]
    assert "https://github.com/bfitz-research/incomplete-map-navigation-lvlm" in pp
    assert "BSD-3-Clause" in pp and SHA in pp and "72 files/395,407B" in pp
    assert "no VLM weights/API keys in repo" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "BSD-3-Clause (LICENSE 1,501B" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Ubuntu 24, ROS 2 Jazzy, NVIDIA Isaac Sim 5.1.0" in deps
    assert "rclpy" in deps and "openai" in deps and "OPENAI_API_KEY" in deps and "gpt-5.4" in deps
    assert "local rclpy/nav2_simple_commander/isaacsim missing" in deps
    assert "no ROS2 Jazzy/Isaac Sim 5.1.0/OpenAI API/GPU/CUDA/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No VLM weights/checkpoints or datasets in repo" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/bfitz-research/incomplete-map-navigation-lvlm" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "BSD-3-Clause LICENSE 1,501B" in rs and "8 commits" in rs and "0 stars/0 forks" in rs
    assert "72 blobs/395,407B" in rs and "72 files/395,407B" in rs and "15 Python/5,433 lines" in rs
    assert "6 PNG maps" in rs and "no VLM weights/checkpoints/datasets/API keys in repo" in rs
    cc = c["cpu_check"]
    assert "15/15 Python AST parse OK (5,433 lines)" in cc and "8/8 YAML parsed" in cc and "2/2 shell bash -n OK" in cc
    assert "make_overlay.py --help OK" in cc and "make_multi_overlay.py --help OK" in cc
    assert "common.py import OK" not in cc and "import common OK" in cc
    assert "synthetic 20x20 mask smoke" in cc and "nearest_safe_waypoint_pixel(6,6,r=5)=(5,5,1)" in cc
    assert "local numpy/yaml/PIL/cv2/matplotlib/openai/requests present; missing rclpy/nav2_simple_commander/isaacsim" in cc
    assert "NOT run ROS2/Nav2" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.29172v1" and audit["paper_date"] == "2026-10-08"
    assert audit["paper_tables"] == 1 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 1 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "6 pages, 8 figures, 1 table" in audit["paper_comments"] and "ICMLA 2026" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"]
    assert "cs.RO primary + cs.AI + cs.ML" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Mississippi State University" in aa and "The University of Alabama" in aa and "bnf159@msstate.edu" in aa
    assert "Code/simulation assets repo" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "BSD-3-Clause" in rs2 and SHA in rs2 and "8 commits" in rs2 and "0 stars/0 forks" in rs2
    assert "72 blobs/395,407B" in rs2 and "72 files/395,407B" in rs2 and "OpenAI API GPT-5.4 via OPENAI_API_KEY" in rs2
    assert "BSD-3-Clause" in audit["repo_license"] and "arXiv nonexclusive-distrib 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "72 files/395,407B" in lc and "15/15 Python AST OK" in lc and "8/8 YAML parsed" in lc
    assert "common.py import + synthetic mask/nearest/euclidean/yaw smoke OK" in lc
    assert "rclpy/nav2_simple_commander/isaacsim missing" in lc
    assert "NOT run ROS2/Nav2/Isaac Sim/LVLM loops/OpenAI API/GPU/CUDA/CARLA" in lc
    assert "no caches" in lc and "test_incomplete_map_nav_contract.py passes" in lc
    assert "2612.29172v1" in source and "2612.29172" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "arXiv nonexclusive-distrib 1.0" in abstract and "arXiv nonexclusive-distrib 1.0" in source
    assert "BSD-3-Clause" in abstract and "BSD-3-Clause" in source

    pipe = d["method"]["pipeline"]
    assert "Ridgeback R100" in pipe and "Franka Research 3" in pipe and "dual ZED cameras" in pipe
    assert "AMCL localization, NavFn global planner, MPPI local controller" in pipe
    assert "office" in pipe and "simple maze" in pipe and "shelved warehouse" in pipe
    assert "Double-VLM" in pipe and "GPT-5.4" in pipe and "keep_plan" in pipe and "replace_plan" in pipe and "ratify_goal_reached" in pipe
    assert "image-space waypoint pixels" in pipe and "NavigateToPose" in pipe
    ev = d["method"]["evaluation"]
    assert "Five repeated trials per method per environment (n=5, 45 total)" in ev
    assert "Office Nav2 5/5 (100%); 0; 0; 8:02.8 [7:54.9-8:36.6]; 62.98 m [62.66-64.27]; 2.22/10.62 m" in ev
    assert "Office Double-VLM 2/5 (40%); 3; 0; 23:13.3 [18:52.3-27:34.2]; 98.63 m [79.14-118.13]; 5.77/11.50 m" in ev
    assert "Office Single-Global VLM 3/5 (60%); 2; 0; 16:30.4 [12:44.9-20:38.3]; 82.93 m [73.26-83.30]; 2.48/10.64 m" in ev
    assert "Maze Nav2 1/5 (20%); 3; 1; 8:54.7 (n=1); 43.41 m (n=1); 4.25/5.36 m" in ev
    assert "Maze Double-VLM 2/5 (40%); 3; 0; 17:33.8 [15:27.4-19:40.1]; 55.28 m [48.45-62.10]; 1.33/2.85 m" in ev
    assert "Maze Single-Global VLM 5/5 (100%); 0; 0; 5:01.6 [4:25.4-7:54.3]; 39.45 m [35.27-54.06]; 0.56/1.90 m" in ev
    assert "Warehouse Nav2 0/5 (0%); 5; 0; -; -; 7.96/10.39 m" in ev
    assert "Warehouse Double-VLM 1/5 (20%); 4; 0; 46:18.3 (n=1); 272.26 m (n=1); 9.40/17.79 m" in ev
    assert "Warehouse Single-Global VLM 0/5 (0%); 5; 0; -; -; 6.46/10.42 m" in ev
    en = d["method"]["evaluation_note"]
    assert "Mobile robot indoor navigation evaluation" in en
    assert "not an autonomous-driving policy, planner or CARLA/fixed-rig 6V/S5/LEAD model/teacher" in en
    assert "OpenAI API calls not made" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "Three Isaac Sim indoor environments" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    assert "Office Nav2 5/5 (100%)/0/0/8:02.8" in mr["table1_navigation"]
    assert "Maze Single-Global VLM 5/5 (100%)/0/0/5:01.6" in mr["table1_navigation"]
    assert "Warehouse Double-VLM 1/5 (20%)/4/0/46:18.3" in mr["table1_navigation"]
    assert "Nav2 succeeds when hidden obstacles are detected early" in mr["findings"]
    assert "geometric planners essential for local execution" in mr["findings"]
    lim = mr["limitations"]
    assert "Only three indoor Isaac Sim environments and n=5 repeated trials" in lim
    assert "closed model, API key, latency/cost not audited" in lim
    assert "no AD/CARLA/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official code/simulation assets repo" in ca["repo_check"]
    assert "BSD-3-Clause" in ca["repo_check"] and SHA in ca["repo_check"] and "72 files/395,407B" in ca["repo_check"]
    assert "Snapshot root 6" in ca["contents"] and "code/ 72 files/395,407B" in ca["contents"]
    assert "15 Python/5,433 lines" in ca["contents"] and "no model weights/datasets/API keys" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "HTML 8 figures/1 table" in tr and "15/15 Python AST OK (5,433 lines)" in tr
    assert "8/8 YAML parsed" in tr and "2/2 shell bash -n OK" in tr
    assert "common.py import OK" in tr and "rclpy/nav2_simple_commander/isaacsim missing" in tr
    assert "NOT run ROS2/Nav2/Isaac Sim/LVLM loops/OpenAI API/GPU/CUDA/CARLA" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "repo BSD-3-Clause (LICENSE 1,501B Copyright (c) 2026 bfitz-research)" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Indoor mobile-robot navigation evaluation" in comp["blockers"][0]
    assert "not an autonomous-driving policy" in comp["blockers"][0]
    assert "Repo code needs Ubuntu 24, ROS 2 Jazzy, NVIDIA Isaac Sim 5.1.0" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16, Bench2Drive, fixed-rig 6V or S5 work-zone evaluation" in comp["blockers"][2]
    assert "Only 3 indoor environments x 5 trials/method" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "VLM high-level route reinterpretation" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    assert "bfitz-research/incomplete-map-navigation-lvlm" in commits and SHA in commits and "commits (8 total; latest first):" in commits
    assert "BSD-3-Clause" in commits and "72 blobs / 395,407B" in commits
    assert "15/15 AST parse OK (5,433 lines)" in cpu
    assert "no __pycache__/.pyc/.pytest_cache" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code_files = [p for p in (REPO / "code").rglob("*") if p.is_file()]
    assert len(code_files) == 72 and sum(p.stat().st_size for p in code_files) == 395407
    assert len([p for p in code_files if p.suffix == ".py"]) == 15
    assert len([p for p in code_files if p.suffix == ".png"]) == 6
    assert not any(p.suffix in {".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not any(p.name in {".env", "credentials.json", "api_key.txt"} for p in code_files)
    assert not (REPO / "code" / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Incomplete-Map Navigation LVLM paper HTML + official repo audit contract check (CPU only).")
    print("  arXiv 2612.29172v1 (2026-10-08, cs.RO+cs.AI+cs.ML, ICMLA 2026 accepted/presented, HTML 8 figures/1 table, paper arXiv nonexclusive-distrib 1.0; Mississippi State University/University of Alabama); repo bfitz-research/incomplete-map-navigation-lvlm BSD-3-Clause LICENSE 1,501B commit " + SHA + "; snapshot root 6 + code/ 72 files/395,407B (15 Python/5,433 lines; 8 YAML; 6 PNG maps; no weights/datasets/API keys)")
    print("  method/results (未实测): Isaac Sim + ROS2/Nav2 (AMCL/NavFn/MPPI/2D LiDAR costmaps; Ridgeback R100 + Franka Research 3 + dual ZED); office/maze/warehouse paired true/incomplete test maps; Nav2 vs Double-VLM (GPT-5.4) vs Single-Global VLM; Office Nav2 100% / Single 60% / Double 40%; Maze Single 100% (5:01.6, 39.45 m, dev 0.56/1.90 m) / Double 40% / Nav2 20%; Warehouse Double 20% / others 0%; VLMs useful for high-level route reinterpretation, Nav2 essential for local execution")
    print("  CPU-only audit: 15/15 Python AST OK; 8/8 YAML parsed; 2/2 shell bash -n OK; pure overlay --help + common.py mask/nearest/euclidean/yaw smoke OK; local rclpy/nav2_simple_commander/isaacsim missing; ROS2/Nav2/Isaac Sim/OpenAI API not run; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for VLM high-level + Nav2 execution separation; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
