#!/usr/bin/env python3
"""CPU-only Reeds–Shepp Marching paper/HTML v1 + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/reeds_shepp_marching")
SHA = "b77004f226f932bc4dc4f0b6868da5a49e602735"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Kinematically Constrained Marching for Optimal Reeds–Shepp")
    assert d["title"] == "Kinematically Constrained Marching for Optimal Reeds–Shepp Nonholonomic Path Planning on 2-D Cartesian Grids"
    assert d["arxiv"] == "2612.07939"
    ver = d["version"]
    assert "v1" in ver and "2026-12-04" in ver and "cs.RO" in ver
    assert "16 pages, 13 figures, 4 tables" in ver and "IEEE Transactions on Robotics, vol. 42, pp. 2215-2230, 2026" in ver
    assert "10.1109/TRO.2026.3695992" in ver and "4 numbered tables (Tables I–IV)/13 figures (Figures 1–13)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "Apache-2.0 LICENSE 11,357B" in ver and SHA in ver
    assert "141 entries/113 blobs/11,445,066B" in ver and "curated snapshot root 6 + code/ 86 files/8,569,392B" in ver
    assert "exclusions 27 images 2,875,674B" in ver and "no weights/datasets" in ver
    assert d["authors"] == ["Ibrahim Ibrahim", "Wilm Decré", "Jan Swevers"]
    aff = " ".join(d["affiliations"])
    assert "KU Leuven" in aff and "Flanders Make@KU Leuven" in aff and "Ibrahim Ibrahim" in aff
    assert "https://github.com/IbrahimSquared/reeds-shepp-marching" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Apache-2.0 LICENSE 11,357B" in d["license"]["repo"]
    assert "paper-version" in d["license"]["repo"] and "nlohmann/json.hpp" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "C++20" in deps and "CMake >=3.16" in deps and "Boost headers" in deps and "SFML 2.5+" in deps
    assert "Flask==3.1.3" in deps and "numpy==2.5.2" in deps and "rtree==1.4.1" in deps
    assert "g++ 14.2.0" in deps and "CMake 3.31.6" in deps and "find_package(Boost REQUIRED)" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights/checkpoints/datasets" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/IbrahimSquared/reeds-shepp-marching" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "15 commits" in rs and "5 stars/1 fork/0 open issues" in rs
    assert "141 entries/113 blobs/11,445,066B" in rs and "20 C++ .cpp" in rs and "11 Python/2,710 lines" in rs
    assert "10 JSON" in rs and "3 CSV" in rs and "26 PNG + 1 JPEG" in rs
    assert "86 files/8,569,392B" in rs and "exclusions 27 images 2,875,674B" in rs
    cc = c["cpu_check"]
    assert "11/11 Python AST OK (2,710 lines)" in cc and "10/10 JSON parsed" in cc and "3/3 CSV parsed" in cc
    assert "cases.csv 900 rows/11 cols" in cc and "results.csv 8,100 rows/50 cols" in cc and "batch_timings.csv 810 rows/18 cols" in cc
    assert "find_package(Boost REQUIRED) missing Boost_INCLUDE_DIR" in cc and "SFML" in cc
    assert "no GPU/CUDA/CARLA" in cc and "no weights/data downloads" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc and "test_reeds_shepp_marching_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Visibility-based kinematically-constrained marching on 2D Cartesian occupancy grids" in pipe
    assert "one-to-all Reeds–Shepp distance field" in pipe and "one-to-one fixed start/goal queries" in pipe
    assert "visibility transport/visibility threshold (0.5 geometric accurate; lower overestimates/higher underestimates)" in pipe and "pivots at obstacle boundaries" in pipe
    assert "gradient-descent (k=5 iterations, tolerance 1e-1 px/deg) optimization of turning angles at pivots" in pipe
    assert "continuous geometric collision checking" in pipe and "C++20/CMake/Boost/SFML" in pipe
    ev = d["method"]["evaluation"]
    assert "551x771 Waffle benchmark map (424,821 pixels)" in ev
    assert "Exp A avg dist 24.797 vs 25.198 vs 25.377" in ev
    assert "Exp D avg 18.708 vs 19.126 vs 19.081, total 3647.991 vs 3729.524 vs 3720.872, roughness 21.057 vs 36.030 vs 57.654" in ev
    assert "Goal reach 10/10 Proposed vs 2/10 RRT* vs 7/10 RRTConnect" in ev
    assert "mean time 0.424 ms vs 100.343 ms vs 36.570 ms" in ev and "mean gap 0.0% vs 7.86% vs 42.95%" in ev
    assert "66.175-246.703 s (diff)" in ev and "66.391-244.879 s (ackermann)" in ev
    assert "Proposed mean 270.9/140.4/214.4 vs Smac 31,762.4/14,801.4/133,156.6 vs Hybrid A* 32,984.9/16,615.7/112,637.6" in ev
    assert "marching 2.958s vs 3.889s (24% less)" in ev and "0 vs 1,439,134 paths with detected collisions on replay" in ev
    assert "900 fixed queries: 900/900 valid paths vs Smac Hybrid A* 428/900 and Smac State Lattice 443/900" in ev
    en = d["method"]["evaluation_note"]
    assert "Nonholonomic 2D occupancy-grid path-planning algorithm/code evaluation" in en
    assert "not an autonomous-driving policy/planner stack" in en and "未实测" in en
    mr = d["metrics_results"]
    assert "2D Cartesian occupancy grids" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "Proposed shortest distances/lower roughness than Smac/Hybrid A*" in mr["results"]
    assert "query time mean 270.9µs vs Smac 31,762.4µs/Hybrid A* 32,984.9µs" in mr["results"]
    lim = mr["limitations"]
    assert "not perception/planning stack" in lim and "sensitive to occupancy-grid noise" in lim
    assert "circular collision envelope conservative" in lim and "no vehicle dynamics/safety constraints" in lim
    assert "CMake build blocked locally by missing Boost/SFML" in lim and "all paper/README numbers 未实测" in lim
    ca = d["code_audit"]
    assert "Official repo https://github.com/IbrahimSquared/reeds-shepp-marching verified Apache-2.0 LICENSE 11,357B" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "141 entries/113 blobs/11,445,066B" in ca["repo_check"]
    assert "86 files/8,569,392B" in ca["repo_check"] and "paper-version tag referenced in README not audited/downloaded" in ca["repo_check"]
    contents = ca["contents"]
    assert "86 files/8,569,392B" in contents and "20 C++ .cpp" in contents and "11 Python/2,710 lines" in contents
    assert "exclusions 27 images 2,875,674B" in contents and "no weights/datasets" in contents
    tr = ca["tests_runtime"]
    assert "11/11 Python AST OK (2,710 lines)" in tr and "10/10 JSON parsed" in tr and "3/3 CSV parsed (cases 900 rows/11 cols; results.csv 8,100 rows/50 cols; batch_timings.csv 810 rows/18 cols)" in tr
    assert "CMake configure with g++ 14.2.0/CMake 3.31.6 failed at find_package(Boost REQUIRED)" in tr
    assert "C++ build/RS_marching/RS_marching_api/GUI/benchmark not run" in tr
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in tr and "test_reeds_shepp_marching_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "repo Apache-2.0 LICENSE 11,357B" in ln and "nlohmann/json.hpp MIT" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Offline nonholonomic 2D occupancy-grid Reeds–Shepp path planner" in comp["blockers"][0]
    assert "Repo C++20 requires Boost headers and SFML 2.5+" in comp["blockers"][1]
    assert "Current repo main is geometric extension of paper implementation" in comp["blockers"][2]
    assert "No vehicle dynamics/safety constraints" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "nonholonomic Reeds–Shepp path planning on 2D occupancy grids" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.07939v1" and audit["paper_date"] == "2026-12-04"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 13
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 13
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "16 pages, 13 figures, 4 tables" in audit["paper_comments"] and "IEEE Transactions on Robotics" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "10.1109/TRO.2026.3695992" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "KU Leuven" in aa and "Flanders Make@KU Leuven" in aa
    assert "https://github.com/IbrahimSquared/reeds-shepp-marching" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "Apache-2.0 LICENSE 11,357B" in rs2 and SHA in rs2 and "15 commits" in rs2
    assert "141 entries/113 blobs/11,445,066B" in rs2 and "86 files/8,569,392B" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "11/11 Python AST OK (2,710 lines)" in lc and "CMake configure" in lc and "find_package(Boost REQUIRED)" in lc
    assert "no caches" in lc and "test_reeds_shepp_marching_contract.py passes" in lc
    assert "2612.07939v1" in abstract and "2612.07939v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "86 files/8,569,392B" in abstract and "86 files/8,569,392B" in source
    assert "https://github.com/IbrahimSquared/reeds-shepp-marching" in commits and "Apache-2.0 LICENSE 11,357B" in commits
    assert "audited_commit: " + SHA in commits and "15 commits" in commits
    assert "141 entries / 113 blobs / 11,445,066B" in commits
    assert "curated snapshot: root 6 + code/ 86 files / 8,569,392B" in commits
    assert "exclusions: 27 images 2,875,674B" in commits
    assert "commits (15 total; latest first):" in commits and SHA in commits and "Document the paper snapshot" in commits
    assert "11/11 Python AST OK (2,710 lines)" in cpu and "10/10 JSON parsed" in cpu and "3/3 CSV parsed" in cpu
    assert "find_package(Boost REQUIRED) missing Boost_INCLUDE_DIR" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 86 and sum(p.stat().st_size for p in code_files) == 8569392
    assert len([p for p in code_files if p.suffix == ".py"]) == 11
    assert len([p for p in code_files if p.suffix == ".json"]) == 10
    assert len([p for p in code_files if p.suffix == ".csv"]) == 3
    assert len([p for p in code_files if p.suffix == ".cpp"]) == 20
    assert len([p for p in code_files if p.suffix == ".hpp"]) == 23
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    lic = (code / "LICENSE").read_text()
    assert "Apache License" in lic and "Version 2.0" in lic
    assert "find_package(Boost REQUIRED)" in (code / "CMakeLists.txt").read_text()
    assert "find_package(SFML 2.5 COMPONENTS graphics REQUIRED)" in (code / "CMakeLists.txt").read_text()
    assert "CMAKE_CXX_STANDARD 20" in (code / "CMakeLists.txt").read_text()
    assert "paper-version" in (code / "README.md").read_text() and "Reeds–Shepp" in (code / "README.md").read_text()
    assert (code / "include/thirdparty/nlohmann/json.hpp").exists()
    for f in ["src/Marching.cpp", "src/MarchingGeometric.cpp", "src/Solver.cpp", "src/main.cpp", "src/interactive_main.cpp", "benchmarks/run.py", "benchmarks/score.py", "gui/server.py", "docs/API.md"]:
        assert (code / f).exists(), f

    print("OK: Reeds–Shepp Marching paper/HTML v1 + official repo audit contract check (CPU only).")
    print("  arXiv 2612.07939v1 (cs.RO, 2026-12-04, 16 pages/13 figures/4 tables, IEEE T-RO vol.42 pp.2215–2230 2026, DOI 10.1109/TRO.2026.3695992, HTML 4 numbered tables/13 figures, paper arXiv nonexclusive-distrib 1.0; KU Leuven/Flanders Make); repo IbrahimSquared/reeds-shepp-marching Apache-2.0 LICENSE 11,357B commit " + SHA + "; tree 141 entries/113 blobs/11,445,066B; snapshot root 6 + code/ 86 files/8,569,392B (excl 27 images 2,875,674B; 20 cpp/23 hpp/11 Python/2,710 lines/10 JSON/3 CSV; no weights/datasets)")
    print("  code audit: 11/11 Python AST OK; 10/10 JSON; 3/3 CSV (900/8,100/810 rows); CMake configure failed missing Boost_INCLUDE_DIR (SFML also absent); no C++ build/GUI/benchmark; local numpy/PIL/matplotlib/rtree/flask import OK; no GPU/CUDA/CARLA; no caches")
    print("  study (未实测): visibility-based Reeds–Shepp marching; Table I shortest/lowest-roughness vs Smac/Hybrid A*; RRT*/RRTConnect 100% success 0.424ms vs 20%/100.343ms and 70%/36.570ms; query mean 270.9µs vs Smac 31,762.4µs; README geometric version 0 vs 1,439,134 collision paths, 900/900 valid vs 428/900/443/900")
    print("  no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for nonholonomic path planning; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
