#!/usr/bin/env python3
"""CPU-only RayLift paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/raylift_occupancy")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("RayLift: Beyond Rank-One Lifting for 3D Occupancy Prediction")
    assert d["title"] == "RayLift: Beyond Rank-One Lifting for 3D Occupancy Prediction"
    assert d["arxiv"] == "2612.26376"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16" in ver and "cs.CV primary + cs.LG + cs.RO" in ver
    assert "no comments/journal ref" in ver and "HTML 9 tables/6 figures" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Hongjung Lee", "Jaewon Lee", "Jihong Park", "Jeongwoo Oh", "Songhwai Oh"]
    aff = " ".join(d["affiliations"])
    assert "Seoul National University" in aff and "Hanyang University" in aff and "Sequor Robotics" in aff
    assert "no author emails" in aff and "OpenAI ChatGPT/Codex" in aff
    pp = d["project_page"]
    assert "No project/code/weights/data URL" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Occ3D-nuScenes" in deps and "SurroundOcc" in deps and "Occ3D-Waymo" in deps
    assert "ALOcc framework with ResNet-50 + FPN" in deps and "8x A100" in deps
    assert "no public code/weights/data" in deps and "no nuScenes/Waymo/Occ3D/CARLA/PyTorch/GPU/CUDA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code found" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False
    assert c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/weights/data repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "no code available to run" in cc
    assert "no nuScenes/Occ3D/SurroundOcc/Waymo/ALOcc/CARLA/PyTorch/GPU/CUDA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.26376v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 9 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 9 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "No comments field" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "cs.CV primary + cs.LG + cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Seoul National University" in aa and "Hanyang University" in aa and "Sequor Robotics" in aa
    assert "no author emails" in aa and "LLM usage statement" in aa
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (9 tables/6 figures)" in lc
    assert "no nuScenes/Occ3D/SurroundOcc/Waymo/ALOcc/CARLA/PyTorch/GPU/CUDA run" in lc
    assert "no caches" in lc and "test_raylift_occupancy_contract.py passes" in lc
    assert "2612.26376v1" in source and "2612.26376" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "arXiv nonexclusive-distrib 1.0" in abstract and "arXiv nonexclusive-distrib 1.0" in source

    pipe = d["method"]["pipeline"]
    assert "rank <=1" in pipe and "rank-collapse obstruction" in pipe
    assert "Multi-Feature Lifting (MFL)" in pipe and "G=8 learned feature heads per ray" in pipe
    assert "Sinkhorn" in pipe and "n_sink=5" in pipe and "tau=1.0" in pipe
    assert "D=88 depth bins over [1,45) m" in pipe and "frustum-level supervision" in pipe
    assert "Causal Ray-Radial Convolution (CRRC)" in pipe and "180 azimuth bins" in pipe
    assert "radial kernel 5, dilation 2" in pipe and "residual scalar alpha initialized to zero" in pipe
    assert "visibility-conditioned temporal fusion" in pipe and "voxel visibility pooling" in pipe
    assert "gradient detachment and temporal warping" in pipe and "704x256" in pipe and "16-frame temporal" in pipe
    assert "AdamW lr 2e-4" in pipe and "batch size 16 across eight A100 GPUs" in pipe and "EMA decay 0.999" in pipe
    assert "12 epochs for Occ3D-nuScenes and Occ3D-Waymo" in pipe and "24 epochs for SurroundOcc" in pipe
    ev = d["method"]["evaluation"]
    assert "700 train/150 val scenes" in ev and "200x200x16" in ev and "camera-only without camera-visible-mask supervision" in ev
    assert "RayIoU_1m 39.6" in ev and "RayIoU_2m 46.4" in ev and "RayIoU_4m 50.2" in ev
    assert "RayIoU 45.4" in ev and "mIoU 39.2" in ev and "5.2 FPS" in ev and "ALOcc 38.0/43.7/37.8/44.7/48.8/6.0 FPS" in ev
    assert "Panoptic-FlashOcc 31.6/38.5/32.8/39.3/43.4/35.6" in ev
    assert "camera-visible-mask supervised mIoU_D/mIoU^m 39.7/46.2 vs ALOcc 38.9/45.5" in ev
    assert "SurroundOcc IoU 35.5/mIoU 24.3/mIoU_D 22.0" in ev and "Occ3D-Waymo mIoU 36.58 vs ALOcc 30.03" in ev
    assert "scalar-lifting baseline 43.9 RayIoU" in ev and "+MFL 44.8" in ev and "+CRRC 44.4" in ev
    assert "effective rank 3.44" in ev and "s2/s1 0.423" in ev and "48.97 vs ALOcc 42.65" in ev
    en = d["method"]["evaluation_note"]
    assert "Camera-only 3D semantic occupancy perception research" in en
    assert "not a driving policy, planner, CARLA/fixed-rig 6V/S5/LEAD" in en
    assert "CARLA is not used" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "Occ3D-nuScenes (700 train/150 val scenes" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_nuscenes"]
    assert "RayLift mIoU 39.2, RayIoU 45.4, RayIoU_1m 39.6, RayIoU_2m 46.4, RayIoU_4m 50.2, 5.2 FPS" in t1
    assert "ALOcc 38.0/43.7/37.8/44.7/48.8/6.0 FPS" in t1 and "Panoptic-FlashOcc 31.6/38.5/32.8/39.3/43.4/35.6 FPS" in t1
    ab = mr["ablations"]
    assert "scalar baseline 38.2 mIoU/43.9 RayIoU" in ab and "+MFL 38.8/44.8" in ab
    assert "+CRRC 38.8/44.4" in ab and "both 39.2/45.4/39.6/46.4/50.2" in ab
    assert "OT 45.4/3.44/0.423" in ab
    ob = mr["other_benchmarks"]
    assert "RayLift mIoU_D 39.7 / mIoU^m 46.2 / 5.2 FPS vs ALOcc 38.9/45.5/6.0 FPS" in ob
    assert "SurroundOcc: RayLift IoU 35.5 / mIoU 24.3 / mIoU_D 22.0 vs ALOcc 34.7/24.0/21.7" in ob
    assert "Occ3D-Waymo: RayLift mIoU 36.58 vs ALOcc 30.03" in ob
    assert "linear Far 45.34/Both 15.86/FG 27.02" in ob and "MLP Far 48.97/Both 18.15/FG 32.01" in ob
    lim = mr["limitations"]
    assert "no explicit Limitations section" in lim and "5.2 FPS on single A100 FP32 is slower than ALOcc 6.0 FPS" in lim
    assert "no public code/weights/data" in lim and "no CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "9 tables/6 figures" in tr and "no code available to execute" in tr
    assert "no nuScenes/Occ3D/SurroundOcc/Waymo/ALOcc/CARLA/PyTorch/GPU/CUDA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Camera-only 3D semantic occupancy prediction research" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "Requires nuScenes/Occ3D/SurroundOcc/Waymo datasets" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16" in comp["blockers"][2] and "no LiDAR/radar fusion" in comp["blockers"][2]
    assert "5.2 FPS on A100 FP32 slower than ALOcc 6.0 FPS" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "camera-based 3D occupancy representation ideas" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: RayLift paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.26376v1 (2026-12-16, cs.CV+cs.LG+cs.RO, no comments/journal ref, HTML 9 tables/6 figures, paper arXiv nonexclusive-distrib 1.0; Seoul National University/Hanyang University/Sequor Robotics; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: camera-only 3D semantic occupancy; scalar LSS rank-one obstruction; RayLift = MFL (8 feature heads/ray, D=88 bins [1,45)m, Sinkhorn OT n_sink=5 tau=1.0, frustum supervision) + CRRC (180 azimuth bins, radial kernel 5 dilation 2, polar-to-Cartesian) + visibility-conditioned temporal fusion (16 frames); ALOcc ResNet-50/FPN 704x256; 12 epochs on 8x A100")
    print("  results (未实测): Occ3D-nuScenes 39.2 mIoU/45.4 RayIoU/39.6 1m/46.4 2m/50.2 4m/5.2 FPS vs ALOcc 38.0/43.7/37.8/44.7/48.8/6.0 FPS; mask-supervised 46.2 vs 45.5; SurroundOcc 35.5 IoU/24.3 mIoU vs 34.7/24.0; Occ3D-Waymo 36.58 vs 30.03 (+6.5); scalar 43.9 -> +MFL 44.8/+CRRC 44.4/both 45.4; OT effective rank 3.44 vs 1.00/2.21; MLP probe Far 48.97 vs 42.65")
    print("  caveats: camera-only occupancy benchmark, no LiDAR/radar/planning/control/CARLA/fixed-rig/S5/LEAD; 5.2 FPS on A100 FP32 slower than ALOcc 6.0 FPS; no code/weights/data; watchlist only for camera 3D occupancy representation; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
