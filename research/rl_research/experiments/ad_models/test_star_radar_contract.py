#!/usr/bin/env python3
"""CPU-only STaR radar semantic occupancy paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/star_radar")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("STaR: Learning Radar Semantic Occupancy with Spatially Grounded Temporal Aggregation")
    assert d["title"] == "STaR: Learning Radar Semantic Occupancy with Spatially Grounded Temporal Aggregation"
    assert d["arxiv"] == "2612.27906"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV primary + cs.RO" in ver
    assert "Published in the 2026 Australasian Conference on Robotics and Automation (ACRA 2026)" in ver
    assert "journal ref Proceedings of the Australasian Conference on Robotics and Automation (ACRA), Canberra, Australia, 2026" in ver
    assert "HTML 8 tables/3 figures" in ver and "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "no own code/weights/data URL" in ver and "total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Sagun Singh Shrestha", "Saimunur Rahman", "Peyman Moghadam"]
    aff = " ".join(d["affiliations"])
    assert "CSIRO Robotics, Australia" in aff and "Queensland University of Technology" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "2026-12-19 GitHub exact-title" in pp and "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "PyTorch" in deps and "DINOv2 ViT-L/14" in deps and "4x NVIDIA H100" in deps
    assert "Jetson AGX Thor" in deps and "no PyTorch/GPU/CUDA/Jetson/CARLA run" in deps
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
    assert "no nuScenes/OmniHD/DINOv2/PyTorch/GPU/Jetson/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.27906v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 3
    assert audit["paper_html_tables"] == 8 and audit["paper_html_figures"] == 3
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Published in the 2026 Australasian Conference on Robotics and Automation (ACRA 2026)" in audit["paper_comments"]
    assert "ACRA 2026" in audit["paper_venue"] and "cs.CV primary + cs.RO" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "CSIRO Robotics" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (8 tables/3 figures)" in lc and "no GPU/Jetson/PyTorch/nuScenes/OmniHD/CARLA run" in lc
    assert "no caches" in lc and "test_star_radar_contract.py passes" in lc
    assert "2612.27906v1" in source and "2612.27906" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "radar semantic occupancy" in pipe and "sparse point/voxel encoder" in pipe
    assert "SE(2)" in pipe and "learned gated residual update" in pipe
    assert "N_h=3 preceding frames (1.5 s at 2 Hz)" in pipe
    assert "DINOv2 ViT-L/14" in pipe and "rank-8 LoRA on the final four transformer blocks" in pipe
    assert "training-time depth supervision" in pipe and "radar-only model has no camera input" in pipe
    ev = d["method"]["evaluation"]
    assert "nuScenes Occupancy validation split" in ev and "6,019 validation frames" in ev
    assert "OmniHD Scenes" in ev and "8,321 training frames" in ev and "3,600-frame test split" in ev and "1,860 rain-or-night test frames" in ev
    assert "PyTorch" in ev and "24 epochs" in ev and "4x NVIDIA H100" in ev and "lr 2e-4" in ev and "8e-4" in ev
    assert "Jetson AGX Thor" in ev and "64GB Jetson AGX Orin" in ev

    mr = d["metrics_results"]
    assert "nuScenes Occupancy validation" in mr["dataset"] and "OmniHD Scenes" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    assert "radar-only STaR 23.72/10.37" in mr["table1_nuscenes"]
    assert "R-LiCROcc 21.3/8.5 (+2.42/+1.87)" in mr["table1_nuscenes"]
    assert "radar+camera STaR 29.07/19.56" in mr["table1_nuscenes"] and "RC-LiCROcc 26.0/17.1" in mr["table1_nuscenes"]
    t2 = mr["table2_omnihd"]
    assert "30.57/18.62" in t2 and "BEVFormer-T* 29.74/17.49" in t2
    assert "36.16/25.74" in t2 and "4DR360 35.05/24.71" in t2
    assert "35.38/24.74" in t2 and "MetaOcc 31.43/20.62" in t2
    t3 = mr["table3_missing"]
    assert "9.01/8.07/6.44" in t3 and "14.58/14.22/13.36" in t3 and "13.66/13.44/12.96" in t3
    t4 = mr["table4_degradation"]
    assert "17.01 -> 18.62" in t4 and "16.21 -> 17.70" in t4 and "14.22 -> 16.44" in t4
    assert "9.88 -> 10.27" in t4 and "6.42 -> 6.52" in t4
    t5 = mr["table5_depth"]
    assert "36.16/25.74" in t5 and "2.93m" in t5 and "51.0%" in t5 and "17.63m" in t5
    t6 = mr["table6_edge"]
    assert "75ms/13.3" in t6 and "304ms/3.3" in t6 and "174ms/5.7" in t6 and "460ms/2.2" in t6 and "500ms" in t6
    t7 = mr["table7_backbone"]
    assert "36.16/25.74" in t7 and "323.7/20.46" in t7 and "35.22/24.31" in t7
    t8 = mr["table8_temporal"]
    assert "22.78/9.06" in t8 and "28.51/17.01" in t8 and "33.07/22.47" in t8
    assert "80% of nuScenes val frames" in t8 and "41.7%" in t8 and "31.7% ground truth" in t8
    lim = mr["limitations"]
    assert "sensitive to substantial radar position errors" in lim
    assert "independently moving objects" in lim and "persistently unavailable" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "8 tables/3 figures" in tr and "no code available to execute" in tr
    assert "no nuScenes/OmniHD/DINOv2/PyTorch/GPU/Jetson/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Radar semantic occupancy perception research" in comp["blockers"][0]
    assert "Requires nuScenes Occupancy/OmniHD Scenes datasets" in comp["blockers"][1]
    assert "No public code/weights/checkpoints or LICENSE found" in comp["blockers"][2]
    assert "Sensitive to substantial radar position errors" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: STaR radar semantic occupancy paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.27906v1 (2026-12-17, ACRA 2026, cs.CV+cs.RO, HTML 8 tables/3 figures (Tables 1-8; Figures 1-3), paper arXiv nonexclusive-distrib 1.0; Sagun Singh Shrestha/Saimunur Rahman/Peyman Moghadam, CSIRO Robotics/QUT; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: radar semantic occupancy with sparse point/voxel encoder; ego-motion-aligned recurrent BEV state over N_h=3 preceding frames (1.5s at 2Hz), SE(2) warp + learned gated residual update; optional DINOv2 ViT-L/14 rank-8 LoRA final 4 blocks camera pathway with learned depth bins + training-only LiDAR depth supervision; occupancy CE + scene-class affinity + aux CE/Lovasz; PyTorch 24 epochs AdamW 4xH100")
    print("  results (未实测): Table 1 nuScenes Occupancy val radar-only STaR 23.72 SC IoU/10.37 mIoU (vs R-LiCROcc 21.3/8.5), radar+camera 29.07/19.56 (vs RC-LiCROcc 26.0/17.1); Table 2 OmniHD Scenes radar-only 30.57/18.62, radar+camera 36.16/25.74 (vs 4DR360 35.05/24.71), rain/night 35.38/24.74 (vs MetaOcc 31.43/20.62); Table 3 missing radar p=.1/.3/.5 STaR 9.01/8.07/6.44 mIoU (hold-last 14.58/14.22/13.36); Table 4 degradation 17.01->18.62 no degradation, 16.21->17.70 50% dropout, 14.22->16.44 no velocity, 0.5m jitter 9.88->10.27, 1.0m 6.42->6.52; Table 6 Jetson AGX Thor R stream 75ms/13.3 FPS, C+R 304ms/3.3 FPS; Orin R stream 174ms/5.7 FPS, C+R 460ms/2.2 FPS; Table 8 N_h 0->3 nuScenes R 9.06->10.37 mIoU, OmniHD R 17.01->18.62, C+R 22.47->25.74")
    print("  caveats: no public code/weights/data; nuScenes/OmniHD only; sensitive to substantial radar position errors; no explicit moving-object compensation; radar-camera degrades if cameras persistently unavailable; no CARLA/B2D/fixed-rig6V/S5/LEAD; no GPU/Jetson/dataset run; S7/S5 radar occupancy temporal aggregation/robustness watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
