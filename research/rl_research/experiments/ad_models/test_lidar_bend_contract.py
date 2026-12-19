#!/usr/bin/env python3
"""CPU-only LiDAR beam-elevation / lidar_bag_correction paper/HTML v1/repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lidar_bend")
SHA = "5477b6d237aeffd925c36606fc6f442d14df25e8"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("The Bend Is in the Data: LiDAR Beam Elevation Errors in Six Public Datasets")
    assert d["title"] == "The Bend Is in the Data: LiDAR Beam Elevation Errors in Six Public Datasets, Estimated from Gravity"
    assert d["arxiv"] == "2612.28101"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO" in ver and "cs.CV" in ver
    assert "22 pages, 6 figures, 11 tables. Submitted to the Journal of Field Robotics" in ver
    assert "no journal ref" in ver and "HTML 11 tables/6 figures" in ver
    assert "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "MOLAorg/lidar_bag_correction" in ver and "BSD-3-Clause" in ver and SHA in ver
    assert "snapshot root 6 + code/ 10 files/70,251B" in ver
    assert d["authors"] == ["José Luis Blanco-Claraco"]
    aff = " ".join(d["affiliations"])
    assert "Department of Engineering and CIESOL" in aff and "University of Almería" in aff
    assert "jlblanco@ual.es" in aff
    pp = d["project_page"]
    assert "https://github.com/MOLAorg/lidar_bag_correction" in pp and "BSD-3-Clause" in pp
    assert SHA in pp and "1 commit" in pp and "1 star/0 forks" in pp and "API 24KB" in pp
    assert "Table 3" in pp and "upon reasonable request" in pp and "code/ 10 files/70,251B" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "BSD-3-Clause" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "numpy, PyYAML, lz4, zstandard" in deps and "no ROS installation needed" in deps
    assert "rosbags" in deps and "local modules numpy/yaml/lz4/zstandard present, rosbags/mcap missing" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    wa = d["weights"]["available"]
    assert "No weights/checkpoints" in wa and "Python correction tool only" in wa and "no datasets/bags included" in wa
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/MOLAorg/lidar_bag_correction" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "BSD-3-Clause" in rs and "10 files/70,251B" in rs and "lidar_correct_bag.py 31,820B" in rs
    assert "verify/check_copy.py 17,706B" in rs and "verify/unit_test.py 7,476B" in rs
    assert "example-uniform.yaml 183B" in rs and "example-per-ring.yaml 258B" in rs
    cc = c["cpu_check"]
    assert "4/4 Python AST OK" in cc and "YAML examples parsed" in cc
    assert "d_elevation_deg 0.1" in cc and "beam_origin_m 0.015" in cc
    assert "CLI --help OK" in cc and "import lidar_correct_bag OK" in cc
    assert "Correction attrs origin/table/uniform" in cc and "correct_cloud/corrected_xyz present" in cc
    assert "verify/unit_test.py not run because rosbags" in cc
    assert "no ROS/bags/datasets/GPU/CUDA/CARLA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28101v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Submitted to the Journal of Field Robotics" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "University of Almería" in " ".join(audit["affiliations"])
    assert "https://github.com/MOLAorg/lidar_bag_correction" in audit["project_page"]
    assert audit["repo_link"] == "https://github.com/MOLAorg/lidar_bag_correction" and audit["repo_verified"] is True
    assert audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "BSD-3-Clause" in rs2 and SHA in rs2 and "1 commit/0 releases" in rs2
    assert "1 star/0 forks" in rs2 and "10 files/70,251B" in rs2 and "no weights/data" in rs2
    assert "BSD-3-Clause" in audit["repo_license"] and "public datasets" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot root 6 + code/ 10 files/70,251B" in lc and "4/4 Python AST OK" in lc
    assert "verify/unit_test.py not run (rosbags/mcap missing)" in lc
    assert "no ROS/bags/datasets/GPU/CUDA/CARLA run" in lc
    assert "no caches" in lc and "test_lidar_bend_contract.py passes" in lc
    assert "2612.28101v1" in source and "2612.28101" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "CIO-LIO, DLIO, FAST-LIO2, GLIM, MOLA-LIO-CV" in pipe
    assert "beam elevation error delta" in pipe and "shallow cone" in pipe and "tilt trajectories" in pipe
    assert "without ground-truth trajectory" in pipe and "accelerometers" in pipe
    assert "lidar_correct_bag.py" in pipe and "ROS1 .bag / ROS2 .mcap / .db3" in pipe
    assert "per-ring" in pipe and "beam_origin_m" in pipe and "OUTPUT.partial" in pipe
    assert "~80 MB memory" in pipe and "~50 MB/s" in pipe
    ev = d["method"]["evaluation"]
    assert "13 public datasets" in ev and "7 LiDAR units calibrated across 6 datasets" in ev
    assert "Odyssey OS1-128" in ev and "VBR backpack OS0-128" in ev and "MCD ATV OS1-128" in ev
    assert "APE ratios and vertical error (z ratio)" in ev
    assert "Ground-truth trajectory not required" in ev
    assert "develops MOLA-LIO and the correction tool" in d["method"]["evaluation_note"]

    mr = d["metrics_results"]
    assert "13 public datasets audited" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_units"]
    assert "Odyssey OS1-128" in t1 and "VBR OS1-64" in t1 and "VBR OS0-128" in t1
    assert "GrandTour Hesai XT32" in t1 and "Newer College 2020 OS1-64" in t1
    assert "FoMo RoboSense Ruby Plus" in t1 and "MCD OS1-128" in t1
    t2 = mr["table2_pooled"]
    assert "119 pairs" in t2 and "0.29->0.03" in t2 and "90/20/9" in t2
    assert "APE ratio 0.84" in t2 and "z ratio 0.48" in t2 and "116/118" in t2
    assert "Odyssey 35 pairs 0.39->0.04" in t2 and "MCD ATV 10 0.99->0.01" in t2
    assert "VBR backpack 15 0.65->0.28" in t2 and "KITTI raw 32 0.69->0.03" in t2
    t3 = mr["table3_null_corrections"]
    assert "Odyssey +0.101±0.010" in t3 and "VBR car -0.084±0.009" in t3
    assert "VBR backpack +0.122±0.041" in t3 and "GrandTour -0.075±0.056" in t3
    assert "Newer College 2020 -0.110±0.040" in t3 and "FoMo -0.114±0.016" in t3
    assert "MCD ATV -0.238±0.012" in t3 and "KITTI raw +0.202±0.014" in t3
    assert "0.205-0.22" in t3 and "within 0.02 deg" in t3 and "six of seven units" in t3
    t4 = mr["table4_kitti"]
    assert "CIO-LIO uncorrected worse 4/6" in t4 and "DLIO 10/11" in t4
    assert "GLIM 11/11" in t4 and "MOLA-LIO-CV 11/11" in t4 and "-0.77->0.00" in t4
    t5 = mr["table5_other_findings"]
    assert "0.5-1.2 deg" in t5 and "20-33 ms" in t5 and "clock offsets" in t5
    t7 = mr["table7_bends"]
    assert "Odyssey -0.24..-0.52" in t7 and "MCD ATV +0.61..+1.26" in t7 and "not calibrated" in t7
    lim = mr["limitations"]
    assert "single angle per unit" in lim and "VBR backpack overshoots" in lim
    assert "estimated from odometry behavior" in lim and "common bias" in lim
    assert "dose" in lim and "upon request" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "MOLAorg/lidar_bag_correction verified BSD-3-Clause" in ca["repo_check"] and SHA in ca["repo_check"]
    assert "code/ 10 files/70,251B" in ca["contents"] and "no weights/data" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4/4 Python AST OK" in tr and "CLI --help OK" in tr and "verify/unit_test.py NOT run" in tr
    assert "no ROS/bags/datasets/GPU/CUDA/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Repo BSD-3-Clause" in ln and "paper arXiv nonexclusive-distrib 1.0" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Offline LiDAR calibration/dataset audit" in comp["blockers"][0]
    assert "Requires public LiDAR/LIO dataset recordings and ROS bags" in comp["blockers"][1]
    assert "estimated from LIO trajectory bend and accelerometers" in comp["blockers"][2]
    assert "Author conflict of interest" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 10, len(code_files)
    assert sum(p.stat().st_size for p in code_files) == 70251
    py = [p for p in code_files if p.suffix == ".py"]
    assert len(py) == 4 and sum(len(p.read_text(errors="ignore").splitlines()) for p in py) > 0
    assert any(p.name == "lidar_correct_bag.py" for p in code_files)
    assert any(p.name == "unit_test.py" for p in code_files)
    assert not any(p.suffix in (".bag", ".mcap", ".db3", ".onnx", ".pt", ".pth") for p in code_files)
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert not any(p.name == ".git" for p in REPO.rglob("*"))

    print("OK: LiDAR beam-elevation / lidar_bag_correction paper/HTML v1/repo audit contract check (CPU only).")
    print("  arXiv 2612.28101v1 (2026-12-17, cs.RO+cs.CV, comments 22 pages/6 figures/11 tables submitted to Journal of Field Robotics, HTML 11 tables/6 figures (Tables 1-11; Figures 1-6), paper arXiv nonexclusive-distrib 1.0; José Luis Blanco-Claraco, University of Almería; GitHub MOLAorg/lidar_bag_correction BSD-3-Clause commit 5477b6d237aeffd925c36606fc6f442d14df25e8, 1 commit/1 star/API 24KB; snapshot root 6 + code/ 10 files/70,251B; no weights/data)")
    print("  method: audit of beam elevation errors in 13 public LiDAR/LIO datasets with 5 open-source LIO methods (CIO-LIO, DLIO, FAST-LIO2, GLIM, MOLA-LIO-CV); trajectories bend against gravity; uniform elevation offset 0.075-0.24 deg; estimate per-LiDAR-unit correction from accelerometer gravity nulls without ground-truth trajectory; lidar_bag_correction writes corrected ROS1 .bag/ROS2 .mcap/.db3 copies (uniform or per-ring d_elevation_deg + beam_origin_m)")
    print("  results (未实测): Table 3 corrections Odyssey +0.101±.010, VBR car -0.084±.009, VBR backpack +0.122±.041, GrandTour -0.075±.056, Newer College 2020 -0.110±.040, FoMo -0.114±.016, MCD ATV -0.238±.012, KITTI raw +0.202±.014 (held-out +0.200; earlier 0.205-0.22), KITTI benchmark +0.204±.003/.205 loader; agreement within 0.02 deg (except one method on two units), held-out confirms 6/7 within 0.02 deg; Table 2 pooled 119 pairs |K| 0.29->0.03 deg/100m, APE lower/equal/higher 90/20/9, APE ratio 0.84, z ratio 0.48, bend reduced 116/118; VBR backpack overshoots; Table 4 KITTI odometry 4-11 seqs improved, geo mean APE 0.85-2.27m, bend -0.69..-0.77 -> ~0")
    print("  code audit: 4/4 Python AST OK; YAML examples parsed; CLI --help OK; import OK with local numpy/PyYAML/lz4/zstandard; Correction attrs origin/table/uniform; correct_cloud/corrected_xyz present; verify/unit_test.py NOT run (rosbags/mcap missing); no ROS/bags/datasets/GPU/CUDA/CARLA run; no caches; test_lidar_bend_contract.py passes")
    print("  caveats: single angle per unit; VBR backpack overshoot; other units variable/uncorrected; estimated from odometry behavior not sensor measurement; common bias loosely bounded; dose linearity tested for one method/unit; author COI (MOLA-LIO + tool); trajectories/per-run results upon request; S7/S5 LiDAR elevation calibration/dataset audit watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
