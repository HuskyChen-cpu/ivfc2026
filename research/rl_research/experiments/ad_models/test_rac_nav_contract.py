#!/usr/bin/env python3
"""CPU-only RAC-Nav paper/abs/project page + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/rac_nav")
SHA = "2b117b47c5454ad0c2282ef6f7ce206cbcb762cb"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("RAC-Nav / RAC-NavBench + RAC-Harness")
    assert d["title"] == "RAC-Nav: Benchmarking and Improving Social Robot Navigation in Dynamic Human Environments"
    assert d["arxiv"] == "2612.28726"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T14:05:36Z" in ver and "cs.RO primary + cs.AI + cs.CV" in ver
    assert "40 pages" in ver and "Project page: this https URL" in ver and "no journal ref" in ver
    assert "no arXiv HTML (HTTP 404)" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "SII-ESILab/RAC-Nav" in ver and "MIT LICENSE 1,067B" in ver and SHA in ver
    assert "tree 257 blobs/11,808,131B" in ver and "snapshot root 6 + code/ 254 files/3,660,717B" in ver
    assert "HF dataset SII-ESILab/RAC-NavBench" in ver and "not downloaded" in ver and "API unreachable/unverified" in ver
    assert d["authors"] == ["Mengyang Li", "Shengmin Song", "Youquan Liu", "Wenhui Wei", "Alan Liang", "Yu Yang", "Runnan Chen", "Yuexin Ma"]
    aff = " ".join(d["affiliations"])
    assert "ShanghaiTech University (1)" in aff and "Shanghai Innovation Institute (ESI Lab) (2)" in aff
    assert "Southeast University (3)" in aff and "Fudan University (4)" in aff
    assert "University of Science and Technology of China (5)" in aff and "Zhejiang University (6)" in aff
    assert "Mengyang Li and Shengmin Song equal contribution" in aff and "Runnan Chen and Yuexin Ma corresponding" in aff
    pp = d["project_page"]
    assert "https://rac-nav.github.io/" in pp and "https://github.com/SII-ESILab/RAC-Nav" in pp
    assert "https://huggingface.co/datasets/SII-ESILab/RAC-NavBench" in pp
    assert "FLUX 102.4 s/4 active contacts/57.0% permitted/Fail" in pp
    assert "GPT-6.2 Astra + FLUX 105.5 s/2/86.1%/Fail" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "MIT License (LICENSE 1,067B, Copyright (c) 2026 SII-ESILab)" in d["license"]["repo"]
    assert "HF dataset SII-ESILab/RAC-NavBench linked, license/gated unverified" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python >=3.11" in deps and "numpy>=1.24,<2" in deps and "requests" in deps
    assert "gym==0.10.9" in deps and "unrealcv==1.3.2" in deps and "shapely, osqp" in deps
    assert "shapely/osqp/gym/unrealcv/torch missing" in deps
    assert "no UnrealZoo/UE/ROS2/GPU/CUDA/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No trained RAC-Nav policy weights/checkpoints in repo" in d["weights"]["available"]
    assert "baselines/registry.json (25 entries)" in d["weights"]["available"]
    assert "SII-ESILab/RAC-NavBench linked but not downloaded/unverified" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/SII-ESILab/RAC-Nav" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "5 commits" in rs and "5 stars/0 forks/0 open issues" in rs
    assert "MIT LICENSE 1,067B" in rs and "257 blobs/11,808,131B" in rs
    assert "200 Python/43,346 lines" in rs and "35 JSON" in rs and "7 MD" in rs and "3 HTML" in rs
    assert "254 files/3,660,717B" in rs and "exclusions = 3 docs webp images 8,147,414B" in rs
    assert "docs/overview.webp 1,127,356B" in rs and "docs/scenes.webp 5,869,628B" in rs and "docs/teaser.webp 1,150,430B" in rs
    assert "no model weights/checkpoints or HF dataset files included" in rs
    assert "25 camera_profiles/registry.json" in rs and "24 test_*.py/247 test functions" in rs
    cc = c["cpu_check"]
    assert "200/200 Python AST OK (43,346 lines)" in cc and "35/35 JSON parsed" in cc
    assert "25 camera profiles" in cc and "25 baseline registry entries" in cc
    assert "rac_navbench.dataset" in cc and "rac_harness.standard_eval" in cc and "rac_harness.report" in cc
    assert "status=passed" in cc and "reset_seeds=[19,20,19]" in cc and "reset_sequence_reproducible=true" in cc
    assert "offline policy reset/act and sensor conversion" in cc and "no UE execution/geometry verification" in cc
    assert "max 1.0m/s/1.0rad/s angular positive left" in cc
    assert "334 passed, 1 failed" in cc and "test_control_cycles_exclude_waiting_for_the_agent" in cc
    assert "control_cycle.jsonl rows empty" in cc and "shapely/osqp/gym/unrealcv" in cc
    assert "NOT run UnrealZoo/UE/simulator" in cc and "no __pycache__/.pyc/.pytest_cache in snapshot" in cc

    pipe = d["method"]["pipeline"]
    assert "RAC-NavBench" in pipe and "RAC-Harness" in pipe
    assert "32 indoor/outdoor/transitional scenes (1,701,012 m²)" in pipe and "269 routes (15.8 km)" in pipe
    assert "Static/Moderate/High" in pipe and "1,614 PointGoal and vision-and-language navigation (VLN) episodes" in pipe
    assert "807 environments and 1,614 tasks" in pipe and "dev_city 6 static routes/1 map" in pipe
    assert "7,800 pedestrians" in pipe and "0.1 s control interval (10 Hz)" in pipe
    assert "asynchronous waypoint buffer" in pipe
    assert "paused, paused_async_guard, realtime_sync, realtime_async, realtime_async_guard" in pipe
    assert "front RGB-D" in pipe and "without LLM calls" in pipe and "model latency" in pipe
    ev = d["method"]["evaluation"]
    assert "SR (task completion)" in ev and "SafeSR (completion with no active pedestrian contact)" in ev
    assert "Strict-SafeSR (completion with no pedestrian contact of any kind)" in ev
    assert "RAC-SR@80 (SafeSR with DCR ≥ 0.80)" in ev and "Ped." in ev and "RC" in ev and "SPL" in ev and "DCR" in ev and "Latency" in ev
    assert "top-level SR equals Strict-SafeSR" in ev and "publication_metrics.SR is pure arrival" in ev
    assert "PointGoal success 0.5 m horizontal/1 m height tolerance" in ev and "VLN explicit STOP within radius" in ev
    assert "0.75 m XY / 120 cm Z / 10 cm release / 3 steps" in ev and "map-cluster bootstrap" in ev
    assert "78.1% PointGoal / 61.7% VLN arrival" in ev and "21.1% / 12.5%" in ev and "human VLN 28.1%" in ev
    assert "up to 62%" in ev and "10 Hz predictive guard raises SafeSR without LLM calls" in ev
    assert "17.2% paused → 6.3% real time" in ev
    assert "5.2× to 32.8% real time" in ev and "2.7× to 46.9% paused" in ev and "4.7%→25.0%" in ev
    assert "FLUX 102.4 s/4 active contacts/57.0% permitted/Fail" in ev
    assert "GPT-6.2 Astra+FLUX 105.5 s/2/86.1%/Fail" in ev and "status=passed" in ev
    en = d["method"]["evaluation_note"]
    assert "Social robot navigation benchmark/harness in UnrealZoo/UE" in en
    assert "not an autonomous-driving policy/planner, CARLA/fixed-rig 6V+5-radar/S5/LEAD model/teacher" in en
    assert "arXiv abstract/project page" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "RAC-NavBench: 32 scenes (1,701,012 m²)" in mr["dataset"] and "1,614 PointGoal+VLN episodes" in mr["dataset"]
    assert "7,800 pedestrians high density" in mr["dataset"] and "HF dataset SII-ESILab/RAC-NavBench" in mr["dataset"]
    res = mr["results"]
    assert "78.1% PointGoal / 61.7% VLN arrival" in res and "SafeSR only 21.1% / 12.5%" in res
    assert "human VLN SafeSR 28.1%" in res and "up to 62%" in res
    assert "17.2% paused→6.3% real time" in res and "5.2× to 32.8% real time" in res
    assert "2.7× to 46.9% paused" in res and "4.7%→25.0%" in res and "status passed" in res
    lim = mr["limitations"]
    assert "Social robot navigation" in lim and "not AD/CARLA/road/fixed-rig6V/S5/LEAD" in lim
    assert "no arXiv HTML (HTTP 404)" in lim and "PDF not downloaded" in lim
    assert "HF dataset RAC-NavBench not downloaded/API unreachable" in lim
    assert "25 external baselines' upstream code/weights not downloaded" in lim
    assert "official pytest 334 passed/1 failed" in lim and "test_control_cycles_exclude_waiting_for_the_agent" in lim
    assert "top-level SR=Strict-SafeSR vs publication_metrics.SR" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/SII-ESILab/RAC-Nav verified MIT LICENSE 1,067B" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "tree 257 blobs/11,808,131B" in ca["repo_check"]
    assert "254 files/3,660,717B" in ca["repo_check"] and "3 docs webp images 8,147,414B" in ca["repo_check"]
    assert "HF dataset SII-ESILab/RAC-NavBench" in ca["repo_check"]
    contents = ca["contents"]
    assert "Snapshot root 6" in contents and "254 files/3,660,717B" in contents
    assert "200 Python/43,346 lines" in contents and "35 JSON" in contents and "24 test_*.py/247 test functions" in contents
    assert "exclusions only docs/overview.webp+docs/scenes.webp+docs/teaser.webp" in contents
    assert "no model weights/checkpoints/benchmark dataset files" in contents
    tr = ca["tests_runtime"]
    assert "200/200 Python AST OK (43,346 lines)" in tr and "35/35 JSON parsed" in tr
    assert "CLI --help OK" in tr and "check-policy status=passed" in tr
    assert "reset_seeds=[19,20,19]" in tr and "reset_sequence_reproducible=true" in tr
    assert "pytest tests 334 passed, 1 failed" in tr and "test_control_cycles_exclude_waiting_for_the_agent" in tr
    assert "shapely/osqp/gym/unrealcv/torch missing" in tr and "NOT run UnrealZoo/UE/simulator" in tr
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "repo MIT LICENSE 1,067B Copyright (c) 2026 SII-ESILab" in ln
    assert "HF dataset SII-ESILab/RAC-NavBench linked but license/gated unverified" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Social robot navigation benchmark/harness in UnrealZoo/UE" in comp["blockers"][0]
    assert "not an autonomous-driving policy/planner" in comp["blockers"][0]
    assert "Repo code needs Python>=3.11 + numpy/scipy/Pillow/requests" in comp["blockers"][1]
    assert "External 25 baselines/checkpoints/weights" in comp["blockers"][2] and "1 pytest failure" in comp["blockers"][2]
    assert "RAC-SR@80, SafeSR, DCR, front RGB-D" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "social robot navigation benchmark and real-time safety-harness design" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.28726v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] is None and audit["paper_figures"] is None
    assert audit["paper_html_tables"] == 0 and audit["paper_html_figures"] == 0
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "40 pages" in audit["paper_comments"] and "no arXiv HTML (HTTP 404)" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"]
    assert "cs.RO primary + cs.AI + cs.CV" in audit["paper_venue"] and "40 pages" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "ShanghaiTech University" in aa and "Shanghai Innovation Institute (ESI Lab)" in aa
    assert "Equal contribution Mengyang Li/Shengmin Song" in aa and "Runnan Chen/Yuexin Ma" in aa
    assert "https://rac-nav.github.io/" in audit["project_page"] and "FLUX 102.4 s/4 active contacts/57.0% permitted/Fail" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "MIT LICENSE 1,067B" in rs2 and SHA in rs2 and "5 commits/5 stars/0 forks" in rs2
    assert "tree 257 blobs/11,808,131B" in rs2 and "254 files/3,660,717B" in rs2
    assert "3 docs webp 8,147,414B" in rs2 and "HF dataset SII-ESILab/RAC-NavBench" in rs2
    assert "MIT (LICENSE 1,067B, Copyright (c) 2026 SII-ESILab)" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "200/200 Python AST OK (43,346 lines)" in lc and "35/35 JSON parsed" in lc
    assert "25 camera profiles/25 registry entries" in lc and "24 test files/247 test functions" in lc
    assert "status=passed" in lc and "reset_seeds=[19,20,19]" in lc and "reset_sequence_reproducible=true" in lc
    assert "pytest 334 passed/1 failed" in lc and "test_control_cycles_exclude_waiting_for_the_agent" in lc
    assert "shapely/osqp/gym/unrealcv/torch missing" in lc
    assert "NOT run UnrealZoo/UE/upstream baselines/Go2/G1/ROS2/GPU/CUDA/CARLA" in lc
    assert "no caches" in lc and "test_rac_nav_contract.py passes" in lc
    assert "2612.28726v1" in abstract and "2612.28726v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "MIT" in abstract and "MIT" in source and "LICENSE 1,067B" in source
    assert "status=passed" in abstract and "status=passed" in source
    assert "254 files/3,660,717B" in source and "254 files/3,660,717B" in abstract

    assert "https://github.com/SII-ESILab/RAC-Nav" in commits and "MIT (LICENSE 1,067B" in commits
    assert "audited_commit: " + SHA in commits and "5 stars/0 forks ; 5 commits" in commits
    assert "tree: GitHub API recursive tree at audited commit = 257 blobs / 11,808,131B" in commits
    assert "curated snapshot: root 6 + code/ 254 files / 3,660,717B" in commits
    assert "exclusions: 3 docs webp images 8,147,414B" in commits
    assert "HF dataset SII-ESILab/RAC-NavBench linked but not downloaded" in commits
    assert "commits (5 total; latest first):" in commits
    for sha, msg in [(SHA, "Link to the published RAC-Nav arXiv preprint"), ("2b4f9d11b84d38ea2bb3634a85e86eb67bd265ec", "Refresh README typography"), ("67238478efadab91d72c9ef1b53b0781b96b1c60", "Include ESI Lab"), ("4a9ef43cab1f6ed1baaadc9d1798a5fb4bee3dd0", "Release RAC-NavBench and RAC-Harness v1.0"), ("0f54eb49f3df3798b8c896144c2887051e2e9811", "Initial commit")]:
        assert sha in commits and msg in commits
    assert "200/200 Python AST parse OK (43,346 lines)" in cpu and "35/35 JSON parsed" in cpu
    assert "status=passed" in cpu and "334 passed, 1 failed in 76.20s" in cpu
    assert "test_control_cycles_exclude_waiting_for_the_agent" in cpu
    assert "NOT run: UnrealZoo/Unreal Engine simulator" in cpu and "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu
    assert "no GPU/CUDA/UnrealZoo/UE/ROS2/CARLA" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 254 and sum(p.stat().st_size for p in code_files) == 3660717
    assert len([p for p in code_files if p.suffix == ".py"]) == 200
    assert len([p for p in code_files if p.suffix == ".json"]) == 35
    assert not any(p.suffix == ".webp" for p in code_files)
    assert not any(p.suffix.lower() in {".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx", ".npz", ".npy", ".parquet", ".zip", ".tar", ".gz", ".pdf"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert len(list((code / "baselines/camera_profiles").glob("*.json"))) == 25
    registry = json.loads((code / "baselines/registry.json").read_text())
    assert len(registry) == 25
    assert (code / "LICENSE").read_text().startswith("MIT License\n\nCopyright (c) 2026 SII-ESILab")
    assert (code / "pyproject.toml").read_text().count('name = "rac-nav"') == 1
    assert "CONTACT_M = .50" in (code / "rac_harness/agent_guard.py").read_text()
    assert "HARD_M = .75" in (code / "rac_harness/agent_guard.py").read_text()
    assert "RAC-SR@80" in (code / "rac_harness/publication_metrics.py").read_text()
    assert 'METRIC_CONTRACT_VERSION = "social_occupancy_seven_metrics_v2_uncovered_noncompliant"' in (code / "rac_harness/metric_contract.py").read_text()
    assert "control_cycle.jsonl" in (code / "rac_harness/agent_realtime.py").read_text()
    assert "test_control_cycles_exclude_waiting_for_the_agent" in (code / "tests/test_agent_realtime.py").read_text()
    assert (code / "docs/RAC_HARNESS.md").exists() and (code / "docs/POINTGOAL.md").exists() and (code / "docs/VLN.md").exists()

    print("OK: RAC-Nav paper abs/project page + official repo audit contract check (CPU only).")
    print("  arXiv 2612.28726v1 (2026-12-17, cs.RO+cs.AI+cs.CV, 40 pages, no arXiv HTML, paper arXiv nonexclusive-distrib 1.0; ShanghaiTech/ESI Lab/Southeast/Fudan/USTC/Zhejiang); repo SII-ESILab/RAC-Nav MIT LICENSE 1,067B commit " + SHA + "; tree 257 blobs/11,808,131B; snapshot root 6 + code/ 254 files/3,660,717B (excl 3 docs webp 8,147,414B; 200 Python/43,346 lines; 35 JSON; no weights/dataset)")
    print("  study (未实测): RAC-NavBench 32 scenes/1,701,012 m²/269 routes/15.8 km/1,614 PointGoal+VLN episodes/Static-Moderate-High/7,800 pedestrians; RAC-Harness 10 Hz guard + async waypoint buffer; moderate frontier LLM 78.1% PointGoal/61.7% VLN arrival but SafeSR 21.1%/12.5% vs human VLN 28.1%; pooled SafeSR 5.2×→32.8% realtime/2.7×→46.9% paused; realtime RAC-SR@80 4.7%→25.0%")
    print("  CPU-only audit: 200/200 Python AST OK; 35/35 JSON parsed; 25 camera profiles/registry entries; check-policy status=passed (offline obs/action/reset); pytest 334 passed/1 failed (test_control_cycles_exclude_waiting_for_the_agent, control_cycle.jsonl empty); local shapely/osqp/gym/unrealcv/torch missing; NOT run UnrealZoo/UE/upstream baselines/Go2/G1/ROS2/GPU/CUDA/CARLA; HF dataset not downloaded/unverified; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for social-navigation benchmark/safety-guard; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
