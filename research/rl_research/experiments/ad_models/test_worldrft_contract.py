#!/usr/bin/env python3
"""CPU-only WorldRFT paper/repo/contract check.

WorldRFT repo is only LICENSE + placeholder readme (no code/weights).
Validates paper facts and placeholder status from local snapshot. No GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/worldrft")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "readme.md").read_text()

    assert d["model"] == "WorldRFT" and d["arxiv"] == "2512.19133"
    assert "v1 (2025-12-22)" in d["version"]
    assert d["venue"] == "AAAI 2026"
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert any("Li Auto" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert d["license"]["repo"] == "Apache-2.0"
    assert license_text.lstrip().startswith("Apache License")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["commit"].startswith("e59a4b99")
    assert d["code"]["commit"].startswith("e59a4b99")

    assert d["code"]["available"] is False
    assert audit["code_available"] is False
    assert audit["weights_available"] is False
    assert audit["files"] == ["LICENSE", "readme.md"]
    assert audit["python_files"] == 0
    assert list(p.name for p in REPO.iterdir() if p.suffix == ".py") == []
    assert "unable to organize the code in time" in readme
    assert "will be sorted out and uploaded soon" in readme
    assert "Code Update Notice" in readme
    assert "unable to organize the code in time" in audit["readme_text"]
    assert d["code"]["status"].startswith("repo only contains")
    assert d["weights"]["available"] is False and d["weights"]["downloaded"] is False

    a = d["architecture"]
    assert "VGGT" in a["spatial_encoder"] and "Grounded-SAM" in a["spatial_encoder"]
    assert "target region" in a["hierarchical_planning"]
    assert "spatial path" in a["hierarchical_planning"]
    assert "temporal trajectory" in a["hierarchical_planning"]
    assert "K=3" in a["local_refinement"] and "deformable" in a["local_refinement"]
    assert "GRPO" in a["rl"] and "collision reward -1" in a["rl"]
    assert "G=10" in a["rl"] and "KL=0.1" in a["rl"]
    assert "8xRTX3090" in a["navsim_training"] and "8xRTX3090" in a["nuscenes_training"]
    assert "100 epochs" in a["navsim_training"] and "10 epochs" in a["navsim_training"]

    ic = d["input_contract"]
    assert ic["navsim_cameras"] == ["CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT"]
    assert "stitched" in ic["navsim_camera_mode"]
    assert ic["navsim_input_resolution_hw"] == [256, 1024]
    assert ic["nuscenes_cameras"] == 6
    assert ic["lidar"] is False and ic["fixed_rig_6v"] is False
    oc = d["output_contract"]
    assert "8 points @0.5s" in oc["navsim_trajectory"]
    assert "6 points @0.5s" in oc["nuscenes_trajectory"]
    assert "50 points @2m" in oc["spatial_path_navsim"]
    assert "Laplace" in oc["target_region"]
    assert oc["s7_direct_dropin"] is False

    m = d["metrics"]
    nav = m["navsim_camera_only"]
    assert nav["il_pdms"] == 87.0 and nav["rft_pdms"] == 87.8
    assert nav["il_nc_dac_ttc_comf_ep"] == [97.5, 96.0, 94.0, 100.0, 80.9]
    assert nav["rft_nc_dac_ttc_comf_ep"] == [97.8, 96.8, 94.0, 100.0, 81.7]
    assert nav["law_pdms"] == 84.6 and nav["diffusiondrive_lidar_pdms"] == 88.1
    nu = m["nuscenes"]
    assert nu["without_rft_avg_l2_m"] == 0.47 and nu["without_rft_avg_collision_pct"] == 0.15
    assert nu["with_rft_avg_l2_m"] == 0.48 and nu["with_rft_avg_collision_pct"] == 0.05
    assert nu["with_rft_ego_avg_l2_m"] == 0.33 and nu["with_rft_ego_avg_collision_pct"] == 0.04
    assert nu["collision_reduction_vs_law_pct"] == 83

    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["camera_only"] is True
    assert c["carla_b2d_closed_loop"] is False and c["s7_direct_dropin"] is False
    assert any("no published code/config/weights" in x for x in c["blockers"])
    assert any("stitched 3-front-camera 256x1024" in x for x in c["blockers"])
    assert "no work-zone/S5 evaluation" in c["s5_relation"]
    assert "87.8" in abstract and "83%" in abstract
    assert "150-byte" in source and "No code/config/weights" in source
    assert "87.8" in source and "0.05%" in source
    assert "No weights/code downloaded" in d["notes"][-1] or "no GPU/CARLA run" in d["notes"][-1]

    print("OK: WorldRFT paper/repo/contract check (CPU only).")
    print("  AAAI 2026; arXiv 2512.19133v1; repo Apache-2.0 placeholder only (2 files, 0 py)")
    print("  VGGT + ResNet + hierarchical target/path/traj + K=3 local refine + GRPO collision reward")
    print("  NavSim 3-front stitched 256x1024 -> 8 pts @0.5s; 87.0 IL / 87.8 RFT PDMS")
    print("  nuScenes 6 cam 360x640 -> 0.05% collision with RFT; trained 8xRTX3090")
    print("  no code/config/weights published; not 6V/CARLA/B2D; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
