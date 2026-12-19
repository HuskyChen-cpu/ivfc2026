#!/usr/bin/env python3
"""CPU-only AA-LIO paper/HTML v1/repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/aa_lio")
SHA = "5914dfd8c0bd43983e877b4b1011241948be8251"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("AA-LIO / Axis-Aware LiDAR-Inertial Odometry for Dynamic and Geometrically Degenerate Road Tunnels")
    assert d["title"] == "AA-LIO: Axis-Aware LiDAR-Inertial Odometry for Dynamic and Geometrically Degenerate Road Tunnels"
    assert d["arxiv"] == "2612.26110"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16" in ver and "cs.RO" in ver
    assert "8 pages, 6 figures, 4 tables. Code: this https URL" in ver and "no journal ref" in ver
    assert "HTML 4 tables/6 figures" in ver and "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "yandanshu/AA-LIO" in ver and "BSD-3-Clause" in ver and SHA in ver
    assert "snapshot root 6 + code/ 95 files/841,771B" in ver
    assert d["authors"] == ["Danshu Yan", "Zhiguo Zhao"]
    aff = " ".join(d["affiliations"])
    assert "Tongji University" in aff and "College of Automotive and Energy Engineering" in aff
    assert "2311386@tongji.edu.cn" in aff and "zhiguozhao@tongji.edu.cn" in aff
    assert "corresponding: Zhiguo Zhao" in aff
    pp = d["project_page"]
    assert "https://github.com/yandanshu/AA-LIO" in pp and "BSD-3-Clause" in pp
    assert SHA in pp and "16 commits" in pp and "13 stars/3 forks" in pp and "8,231KB" in pp
    assert "huggingface.co/yandanshu/AA-LIO" in pp and "not downloaded/unverified" in pp
    assert "code/ 95 files/841,771B" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "BSD-3-Clause" in d["license"]["repo"]
    assert "tunnel_classifier.onnx" in d["license"]["repo"] and "cross_section_seg.onnx" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "ROS Noetic" in deps and "GTSAM" in deps and "ONNX Runtime" in deps
    assert "OpenCV/PCL" in deps and "optional Ceres" in deps and "none built/run locally" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    wa = d["weights"]["available"]
    assert "tunnel_classifier.onnx" in wa and "188,557B" in wa and "6,256,598B" in wa
    assert "excluded from curated snapshot" in wa and "not downloaded/unverified" in wa
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/yandanshu/AA-LIO" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "BSD-3-Clause" in rs and "101 files/9,360,505B" in rs and "code/ 95 files/841,771B" in rs
    assert "8 Python/883 lines" in rs and "56 C++/header files" in rs and "9 YAML" in rs
    assert "excluding 2 ONNX weights" in rs and "4 docs PNG" in rs and "no dataset" in rs
    cc = c["cpu_check"]
    assert "8/8 Python AST OK" in cc and "9 YAML parsed" in cc
    assert "preprocess/map/intensity/registration/imu/backend/tunnel/debug/max_num_threads" in cc
    assert "56 C++/header files 18,675" in cc
    assert "ONNX weights referenced by README/config but excluded" in cc
    assert "no build/ROS/ONNX/GPU/CUDA/GEODE/HK-MEMS/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.26110v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Code: this https URL" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Tongji University" in " ".join(audit["affiliations"])
    assert "https://github.com/yandanshu/AA-LIO" in audit["project_page"]
    assert audit["repo_link"] == "https://github.com/yandanshu/AA-LIO" and audit["repo_verified"] is True
    assert audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "BSD-3-Clause" in rs2 and SHA in rs2 and "16 commits/0 releases" in rs2
    assert "13 stars/3 forks" in rs2 and "101 files/9,360,505B" in rs2 and "code/ 95 files/841,771B" in rs2
    assert "HF link listed but not downloaded/unverified" in rs2
    assert "BSD-3-Clause" in audit["repo_license"] and "GEODE/HK-MEMS" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot root 6 + code/ 95 files/841,771B" in lc and "8/8 Python AST OK" in lc
    assert "local numpy/yaml present, ROS/GTSAM/PCL/OpenCV/ONNX Runtime/Ceres/torch/ultralytics missing" in lc
    assert "no build/ROS/ONNX/GPU/CUDA/GEODE/HK-MEMS/CARLA run" in lc
    assert "no caches" in lc and "test_aa_lio_contract.py passes" in lc
    assert "2612.26110v1" in source and "2612.26110" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "BIEVR-LIO/COIN-BIEVR bump-image-enhanced voxel map" in pipe
    assert "32x256 spherical range image" in pipe
    assert "4-layer CNN" in pipe and "sigmoid" in pipe
    assert "p_k>=0.7" in pipe and "p_k<=0.3" in pipe and "Nc=10" in pipe
    assert "2-DoF circular-arc axis" in pipe and "Huber-robust nonlinear least squares" in pipe
    assert "128x256" in pipe and "YOLO26 segmentation" in pipe and "cross_section_seg.onnx" in pipe
    assert "axial and non-axial groups" in pipe and "total-weight conservation" in pipe
    assert "4-DoF yaw+3D translation" in pipe and "iSAM2" in pipe
    ev = d["method"]["evaluation"]
    assert "GEODE Urban Tunnel" in ev and "14.3 km" in ev and "VLP-16" in ev and "MTi-30" in ev
    assert "HK-MEMS Tunnel" in ev and "RoboSense M1" in ev and "120x25" in ev
    assert "LIO-SAM, FAST-LIO2, Faster-LIO, DLIO, COIN-LIO, Dynamic-LIO, BIEVR-LIO, DALI-SLAM, GenZ-LIO" in ev
    assert "Cross-tunnel generalization" in ev and "4-fold CV" in ev
    assert "Leave-one-out ablation" in ev and "CPU-only per-module runtime" in ev
    assert "no separate limitations section" in d["method"]["evaluation_note"]

    mr = d["metrics_results"]
    assert "GEODE Urban Tunnel" in mr["dataset"] and "HK-MEMS Tunnel" in mr["dataset"]
    assert "17 real tunnel sequences" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_geode"]
    assert "20.27/1.80" in t1 and "51.64/1.53" in t1 and "70.70/1.38" in t1
    assert "55.7%-94.6%" in t1 and "GEODE mean 47.54 m" in t1
    assert "BIEVR-LIO 01 503.89/20.48" in t1 and "DLIO 01 376.25/29.72" in t1
    t2 = mr["table2_hkmems"]
    assert "AT1 25.55/11.05" in t2 and "CT1 36.10/–" in t2 and "CT2 64.01/19.52" in t2
    assert "HT3 8.85/4.35" in t2 and "WT2 4.41/10.79" in t2
    assert "mean 24.28 m" in t2 and "9/11 valid-barometer sequences" in t2
    ab = mr["ablation"]
    assert "516.12 m" in ab and "6024.27 m" in ab
    assert "HT3 8.85->179.56 m" in ab and "40.06 m" in ab
    assert "5232.99 m" in ab and "6/17 sequences diverge" in ab
    t3 = mr["table3_cross_tunnel"]
    assert "94.92%" in t3 and "94.71%" in t3 and "94.01%" in t3 and "95.47%" in t3
    t4 = mr["table4_runtime"]
    assert "GEODE total 9.25" in t4 and "HK-MEMS total 17.62" in t4 and "100 ms" in t4
    lim = mr["limitations"]
    assert "no separate Limitations section" in lim and "two public tunnel datasets" in lim
    assert "4-DoF gravity-preserving projection" in lim and "ONNX weights" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "yandanshu/AA-LIO verified BSD-3-Clause" in ca["repo_check"] and SHA in ca["repo_check"]
    assert "code/ 95 files/841,771B" in ca["contents"] and "excluded 2 ONNX weights" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "8/8 Python AST OK" in tr and "9 YAML parsed" in tr and "56 C++/header files 18,675" in tr
    assert "no build/ROS/ONNX/GPU/CUDA/GEODE/HK-MEMS/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Repo BSD-3-Clause" in ln and "paper arXiv nonexclusive-distrib 1.0" in ln
    assert "HF model link not downloaded/unverified" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Tunnel-specific LiDAR-inertial odometry" in comp["blockers"][0]
    assert "Requires Ubuntu 20.04 ROS Noetic" in comp["blockers"][1]
    assert "ONNX weights" in comp["blockers"][2] and "HF link not downloaded/unverified" in comp["blockers"][2]
    assert "Evaluation only on two tunnel datasets" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 95, len(code_files)
    assert sum(p.stat().st_size for p in code_files) == 841771
    py = [p for p in code_files if p.suffix == ".py"]
    assert len(py) == 8 and sum(len(p.read_text(errors="ignore").splitlines()) for p in py) == 883
    cpp = [p for p in code_files if p.suffix in (".cpp", ".h", ".hpp")]
    assert len(cpp) == 56
    assert not any(p.suffix == ".onnx" or p.suffix == ".png" for p in code_files)
    assert any(p.name == "CMakeLists.txt" for p in code_files)
    assert any(p.name == "params.yaml" for p in code_files)
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert not any(p.name == ".git" for p in REPO.rglob("*"))

    print("OK: AA-LIO paper/HTML v1/repo audit contract check (CPU only).")
    print("  arXiv 2612.26110v1 (2026-12-16, cs.RO, comments 8 pages/6 figures/4 tables + Code URL, HTML 4 tables/6 figures (Tables I-IV; Figures 1-6), paper arXiv nonexclusive-distrib 1.0; Danshu Yan/Zhiguo Zhao, Tongji University; GitHub yandanshu/AA-LIO BSD-3-Clause commit 5914dfd8c0bd43983e877b4b1011241948be8251, 16 commits/13 stars/3 forks/API 8,231KB; snapshot root 6 + code/ 95 files/841,771B; excluded 2 ONNX weights + 4 docs PNG; HF link not downloaded/unverified)")
    print("  method: pure-CPU tightly-coupled LIO built on BIEVR/COIN-BIEVR bump-image voxel map+intensity; 32x256 range-image 4-layer CNN tunnel detector + hysteresis .7/.3/Nc=10; trajectory-slope-plane 2-DoF circular-arc axis (Huber NLS); 128x256 cross-section grid + YOLO26 ONNX single-frame dynamic filter; axial/non-axial grouped weight normalization; 4-DoF gravity-preserving yaw+translation iSAM2 factor graph")
    print("  results (未实测): Table I GEODE AA-LIO 01 20.27/1.80, 02 51.64/1.53, 03 70.70/1.38 (mean 47.54m; 55.7-94.6% APE reduction; all 3 first); Table II HK-MEMS AT1 25.55/11.05, CT1 36.10/-, CT2 64.01/19.52, CT3 12.54/10.72, ET1 33.30/21.98, ET2 18.93/19.34, ET3 73.44/14.09, ET4 14.31/6.54, HT1 15.65/21.49, HT2 18.07/-, HT3 8.85/4.35, WT1 4.88/-, WT2 4.41/10.79 (2D APE lowest all 14, mean 24.28m; alt 9/11 first, 2/11 second); ablation w/o DF HK mean 516.12m (AT1 6024.27m), w/o AWN HT3 8.85->179.56m/HK 40.06m, w/o GP 6/17 diverge/HK 5232.99m; Table III cross-tunnel detector 94.92%/F1 94.01%, dynamic seg mIoU 94.71%/F1 95.47%; Table IV CPU 9.25ms GEODE/17.62ms HK-MEMS")
    print("  code audit: 8/8 Python AST OK; 9 YAML parsed (params.yaml + 8 sensor configs); 56 C++/header files; 18,675 combined Python+C++ lines; CMake/package present; local numpy/yaml present, ROS/GTSAM/PCL/OpenCV/ONNX Runtime/Ceres/torch/ultralytics missing; ONNX weights excluded; no build/ROS/ONNX/GPU/CUDA/GEODE/HK-MEMS/CARLA run; no caches; test_aa_lio_contract.py passes")
    print("  caveats: no separate Limitations section; two tunnel datasets only; 4-DoF projection assumes roll/pitch preservation; cross-tunnel 8 tunnels/4 folds; ONNX weights excluded/HF unverified; S7/S5 GNSS-denied tunnel LIO watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
