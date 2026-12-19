#!/usr/bin/env python3
"""CPU-only WorkIng paper/HTML/curated GitHub code contract check."""
from __future__ import annotations

import ast
import json
import subprocess
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/working")
COMMIT = "e4497abe1318c514e5bedfe05afdc8f0c8605960"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("WorkIng")
    assert d["title"] == "WorkIng: A Real-World and Synthetic Highway Work-Zone Benchmark Dataset for Autonomous Navigation"
    assert d["arxiv"] == "2610.41772"
    assert "v1" in d["version"] and "2026-10-30" in d["version"] and "cs.CV" in d["version"]
    assert "Accepted to WACV 2027, 19 pages including supplementary material, (c) 2027 IEEE personal use permitted" in d["version"]
    assert "no journal ref" in d["version"] and "12 numbered tables/12 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "code repo MIT with third-party vendored licenses" in d["version"]
    assert "WACV 2027" in d["venue"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Xujun Xie" and d["authors"][-1] == "Torsten Schön"
    assert any("Ingolstadt" in a for a in d["affiliations"]) and any("München" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "root LICENSE MIT" in d["license"]["repo"] and "2026 Computer Vision for Intelligent Mobility Systems" in d["license"]["repo"]
    assert "doi:10.7910/DVN/PD1SGT" in d["license"]["repo"] and "XujunXie-dev/WorkIng-Dataset" in d["license"]["repo"]
    assert "128-channel LiDAR, six RGB cameras, RTK-GPS" in d["license"]["deps"]
    assert "CARLA 0.9.15" in d["license"]["deps"] and "torch1.13.1+cu117" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/cvims/WorkIng" and d["code"]["commit"] == COMMIT
    assert COMMIT in d["code"]["release_scope"] and "2026-12-04T11:00:25Z" in d["code"]["release_scope"]
    assert "tree 2,395 entries/2,044 blobs/380,604,318B raw" in d["code"]["release_scope"]
    assert "74 selected project/core files/1,057,897B" in d["code"]["release_scope"]
    assert "51 Python/21,878 lines" in d["code"]["release_scope"]
    assert "51 Python AST-parse pass" in d["code"]["cpu_check"] and "1 YAML safe_load pass" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "XujunXie-dev/WorkIng-Dataset" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_pages"] == 19 and audit["paper_tables"] == 12 and audit["paper_figures"] == 12
    assert audit["paper_license"] == "CC BY 4.0" and audit["paper_date"] == "2026-10-30"
    assert "root LICENSE MIT" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2610.41772v1" in source and COMMIT in source
    assert "12 numbered tables/12 figures" in source and "CC BY 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert COMMIT in commits and "2026-12-04T11:00:25Z" in commits
    assert "2,044 blobs / 380,604,318" in commits and "74 selected project/core files / 1,057,897" in commits
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "WorkIng-Highway high work-zone coverage, C+L, 360° cameras, RTK-GPS" in mr["dataset_tables1_2_3"]
    assert "Day CenterPoint 0.76/79.40" in mr["detection_table4"]
    assert "CARLA CenterPoint 0.97/94.65" in mr["detection_table4"]
    assert "W+D+C .79/80.75, .86/87.63" in mr["detection_ablation_table5"]
    assert "Day UniAD_tiny 0.74/2.14, VAD_tiny 0.62/1.87" in mr["planning_tables7_8_9"]
    assert "VAD_tiny L2 avg 0.66m, collision 0.86%, DS 0.65, RC 0.76, IP 0.85" in mr["planning_tables7_8_9"]
    assert "one German highway corridor" in mr["limits"]
    assert "CARLA0.9.15 not CARLA0.9.16/B2D0.0.4" in mr["limits"]
    assert "未实测" in d["notes"][-1]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is True and comp["work_zone"] is True
    assert comp["code_available"] is True and comp["real_six_camera_128lidar"] is True
    assert comp["dataset_carla_0915"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is True and comp["s7_candidate"] is False
    assert "Highway work-zone benchmark/dataset" in comp["blockers"][0]
    assert "CARLA 0.9.15 (not 0.9.16/B2D 0.0.4)" in comp["blockers"][1]
    assert "Legacy stack Python3.9/torch1.13.1+cu117/CUDA11.7" in comp["blockers"][2]
    assert "Curated snapshot excludes heavy maps/weights/data/route XML" in comp["blockers"][3]
    assert "S5 work-zone dataset/benchmark + perception/planning baseline watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "not s5" in comp["s5_relation"].lower()
    assert cpu_out.startswith("OK:")

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 74, len(files)
    assert len(py) == 51, len(py)
    assert sum(p.stat().st_size for p in files) == 1057897
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert py_lines == 21878, py_lines
    forbidden = {
        ".h5", ".npy", ".npz", ".pdf", ".gif", ".png", ".jpg", ".jpeg", ".xml", ".xosc",
        ".map", ".ipynb", ".zip", ".parquet", ".tfrecord", ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc",
    }
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert p.stat().st_size < 150_000, p
    for p in py:
        ast.parse(p.read_text(errors="ignore"))
    yml_files = sorted(code.rglob("*.yaml")) + sorted(code.rglob("*.yml"))
    assert len(yml_files) == 1
    for p in yml_files:
        yaml.safe_load(p.read_text())
    sh_files = sorted(code.rglob("*.sh")) + sorted(code.rglob("*.bash"))
    assert len(sh_files) == 6
    for p in sh_files:
        subprocess.run(["bash", "-n", str(p)], check=True)
    assert not (code / "docs/case_study.pdf").exists()
    assert not list(code.rglob("*.h5")) and not list(code.rglob("*.npy"))

    assert "MIT License" in (code / "LICENSE").read_text() and "Computer Vision for Intelligent Mobility Systems" in (code / "LICENSE").read_text()
    readme = (code / "README.md").read_text()
    assert "128-channel LiDAR, six RGB cameras, and RTK-GPS" in readme
    assert "CARLA 0.9.15" in readme and "24 regulation-aware scenarios" in readme
    assert "Harvard Dataverse" in readme and "XujunXie-dev/WorkIng-Dataset" in readme
    docs_data = (code / "docs/DATASET.md").read_text()
    assert "CARLA 0.9.15" in docs_data and "128-ch LiDAR, 6 cameras, RTK-GPS" in docs_data
    for topo in ["SingleLaneClosure", "LateralLaneShift", "HalfRoadClosure", "DoubleLaneClosure", "ShoulderWorkZone", "InteriorWorkZone"]:
        assert topo in docs_data, topo
    assert "rgb_front" in docs_data and "lidar" in docs_data
    wzcfg = (code / "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/road_wz_config.py").read_text()
    for loc in ["eu", "dach", "nordic", "china", "australia", "us"]:
        assert f'"{loc}"' in wzcfg, loc
    for name in [
        "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/basic_workzone.py",
        "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/bidirectional_4lane_workzone.py",
        "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/boundary_workzone.py",
        "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/double_lane_closure.py",
        "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/interior_lane_closure.py",
        "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/three_lanes_shift.py",
        "WorkIng_CARLA/scenario_runner_autopilot/srunner/scenarios/highway_entrance_workzone.py",
        "WorkIng_CARLA/team_code/autopilot.py",
        "WorkIng_CARLA/team_code/privileged_route_planner.py",
        "WorkIng_perception/configs/BEVFusion/carla/carla_bevfusion_lidar-cam_voxel0075_second_secfpn_8xb4-cyclic-20e_nus-working-3d.py",
        "WorkIng_perception/configs/CenterPoint/carla/carla_centerpoint_voxel0075_second_secfpn_8xb4-cyclic-20e_nus-working-3d.py",
        "WorkIng_perception/configs/PETR/carla/carla_petr_vovnet_gridmask_p4_960x384-nus-working.py",
        "WorkIng_perception/mmdet3d/evaluation/metrics/nuscenesworking_metric.py",
        "WorkIng_planning/adzoo/vad/configs/VAD/VAD_base_e2e_carla.py",
        "WorkIng_planning/adzoo/vad/configs/VAD/VAD_base_e2e_workIng.py",
        "WorkIng_planning/adzoo/uniad/configs/stage2_e2e/tiny_e2e_carla.py",
        "WorkIng_planning/adzoo/uniad/configs/stage2_e2e/tiny_e2e_workIng.py",
        "WorkIng_planning/mmcv/datasets/prepare_WorkIngPlanning.py",
        "dataset_scripts/create_working_perception_dataset.sh",
        "dataset_scripts/create_working_planning_dataset.sh",
    ]:
        assert (code / name).stat().st_size > 100, name
    assert "NuScenesWorkIngDataset" in (code / "WorkIng_perception/configs/CenterPoint/carla/carla_centerpoint_voxel0075_second_secfpn_8xb4-cyclic-20e_nus-working-3d.py").read_text()
    assert "def " in (code / "WorkIng_planning/tools/check_data_pipeline.py").read_text()
    assert "def " in (code / "dataset_scripts/data_conversion/carla_conversion/generate_working-planning_pkl.py").read_text()

    print("OK: WorkIng paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2610.41772v1 (2026-10-30, cs.CV, Accepted to WACV 2027, 19 pages including supplementary, (c) 2027 IEEE personal use permitted, no journal ref; HTML 12 numbered tables/12 figures; PDF not downloaded; paper CC BY 4.0; TH Ingolstadt AImotion Bavaria/TUM; 5 authors)")
    print("  repo cvims/WorkIng main commit e4497abe1318c514e5bedfe05afdc8f0c8605960 (2026-12-04T11:00:25Z; created 2026-10-26; API size 94,769KB; root LICENSE MIT Copyright 2026 Computer Vision for Intelligent Mobility Systems; tree 2,395 entries/2,044 blobs/380,604,318B raw; curated snapshot 6 root files + code/ 74 files/1,057,897B (51 Python/21,878 lines; 9 MD/5 SH/1 BASH/3 TXT/1 YAML/4 no-ext) excluding maps h5 225.55MB/npy 78.30MB/PDF 22.23MB/images 19.45MB/route XML 4.06MB/route maps/notebooks/non-curated vendored code; no datasets/weights downloaded)")
    print("  dataset: WorkIng-Highway real 360° 128-ch LiDAR+6 RGB cameras+RTK-GPS 32km/12,000+ annotated frames/227,399 tracked 3D boxes/six topologies/day-night; WorkIng-CARLA CARLA 0.9.15 24 regulation-aware scenarios/6 topologies/6 standards(DE/US/UK/FR/NL/AT)/100+ assets; perception CenterPoint/PETR/BEVFusion+NuScenesWorkIng metric; planning VAD/UniAD open-loop+closed-loop")
    print("  results (paper HTML, 未实测): Table4 detection Day CenterPoint .76/79.40 PETR .37/43.52 BEVFusion .75/76.59; Night .78/81.55/.33/44.04/.78/77.71; CARLA .97/94.65/.56/61.35/.93/85.12; Table5 W+D+C CenterPoint .79/80.75/.86/87.63, BEVFusion .83/84.98/.88/87.69, PETR .41/52.27/.44/52.31; Tables7-9 VAD_tiny open-loop .62m/1.87% Day, .94m/2.16% Night; closed-loop CARLA L2 .66m/coll .86%/DS .65/RC .76/IP .85; W+C .53/.83m 1.09/1.78%")
    print("  CPU checks: 51 Python/21,878 lines AST-pass; 1 YAML safe_load pass; 5 SH+1 BASH syntax pass; README/LICENSE/docs/DATASET/INSTALL/TRAIN_EVAL/configs/CARLA work-zone scenarios/dataset conversion checks pass; no tests in curated snapshot; no GPU/CARLA/torch/mmcv/datasets/weights run")
    print("  caveats: WorkIng-Highway single German corridor/day-night; WorkIng-CARLA CARLA0.9.15 not 0.9.16/B2D0.0.4; real/synthetic not interchangeable; C-only detection/planning poor (.13/18.37 etc; 8.32/9.33m); legacy Python3.9/torch1.13.1+cu117/CUDA11.7 + conflicting mmcv; 6 RGB+128ch LiDAR no radar; no S7 fixed-rig/S5 runtime/LEAD; S5 work-zone dataset/benchmark + perception/planning baseline watchlist; not deployable S7/S5 candidate/teacher; 未实测")


if __name__ == "__main__":
    main()
