#!/usr/bin/env python3
"""CPU-only NAVSIMv2+ paper/project-page/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/navsimv2plus")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "NAVSIMv2+" and d["arxiv"] == "2612.18155"
    assert "v1" in d["version"] and "19 pages" in d["version"] and "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 5 and d["authors"][0] == "Youngwan Jin"
    assert "Hyundai Rotem" in d["affiliations"][0] and "Yonsei University" in d["affiliations"][1]
    assert "nonexclusive" in d["license"]["paper"]
    assert "Code soon" in d["license"]["repo"] and "Dataset soon" in d["license"]["repo"]
    assert "CC BY-NC-SA 4.0" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["code"]["project_page"] == "https://thatnn-jin.github.io/navsimv2plus/"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "Code soon" in audit["license_file"] and "CC BY-NC-SA 4.0" in audit["license_file"]
    assert "13,655" in abstract and "FuseDrive" in abstract and "93.2" in abstract
    assert "Code/dataset not released yet" in source or "Code soon" in source
    assert "13,655" in source and "193,792" in source and "10,982" in source
    assert "not CARLA" in source or "Not S7/S5 deployable" in source
    assert "CC BY-NC-SA 4.0" in source and "arXiv nonexclusive-distrib 1.0" in source

    m = d["metrics"]
    ds = m["dataset_stats"]
    assert ds["navhard_logs"] == 76 and ds["navhard_segments"] == 225
    assert ds["navhard_stage2_scenes"] == 5462
    assert ds["rendered_lidar_sweeps"] == 13655 and ds["rendered_vehicle_boxes"] == 193792
    assert "10,982 / 12,146 (90.4%)" in ds["navtest_night_scenes_kept"]
    assert ds["navhard_night_scene_pairs_scored"] == "188 / 225"
    val = m["synthetic_lidar_validation"]
    assert val["SplatAD"]["Chamfer_m2"] == 0.472 and val["SplatAD"]["F_score"] == 0.825
    assert val["base_planner_DiffusionDrive"]["real_LiDAR_S1_mIoU"] == 50.6
    assert val["base_planner_DiffusionDrive"]["synthetic_LiDAR_S1_mIoU"] == 49.6
    night = m["synthetic_night_validation_navtest"]
    assert night["FID_synthetic_night"] == 87.0 and night["FID_optical_-4EV"] == 98.8
    assert night["edge_F1_synthetic_night"] == 0.923
    t3 = m["paired_evaluation_table3"]
    assert t3["DiffusionDrive_C"]["day_navtest_PDMS"] == 86.6
    assert t3["DiffusionDrive_CL"]["day_navtest_PDMS"] == 88.0
    assert t3["DiffusionDrive_CL"]["night_navtest_PDMS"] == 85.7
    assert t3["DiffusionDrive_CL"]["delta_day_PDMS"] == "+1.4"
    assert t3["DiffusionDrive_CL"]["delta_night_PDMS"] == "+4.7"
    assert t3["TransFuser_CL"]["delta_day_navhard_EPDMS"] == "+0.0"
    why = m["why_lidar_helps_diffusiondrive_navtest"]
    assert why["tight_road_EPDMS_delta"] == 3.1 and why["wide_road_EPDMS_delta"] == -0.1
    assert why["boundary_error_28_32m"]["C"] == 1.42 and why["boundary_error_28_32m"]["CL"] == 1.05
    fd = m["fusedrive"]
    assert fd["params_M"] == 65.0 and fd["perception_params_M"] == 56.0
    assert fd["day_navtest_PDMS"] == 93.2 and fd["day_navtest_EPDMS"] == 91.4
    assert fd["night_navtest_PDMS"] == 90.9 and fd["night_navtest_EPDMS"] == 89.6
    assert fd["mean_navtest_PDMS"] == 92.1 and fd["mean_navtest_EPDMS"] == 90.5
    assert fd["day_navhard_EPDMS"] == 51.2 and fd["night_navhard_EPDMS"] == 47.9
    ab = m["ablation_table6_fusedrive_navtest"]
    assert ab["with_LiDAR"]["PDMS"] == 92.5 and ab["without_LiDAR"]["PDMS"] == 91.9
    assert ab["with_LiDAR"]["DAC_fail_scenes"] == 210 and ab["without_LiDAR"]["DAC_fail_scenes"] == 227
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["radar_eval"] is False
    assert comp["code_available"] is False and comp["paired_modality_benchmark"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: NAVSIMv2+ paper/project-page/license/contract check (CPU only).")
    print("  arXiv 2612.18155v1 (2026-12-11, 19 pages, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; Hyundai Rotem/Yonsei)")
    print("  project page navsimv2plus says Code soon/Dataset soon; paper code+dataset released upon publication; images/synthetic data CC BY-NC-SA 4.0")
    print("  adds 13,655 synthetic LiDAR sweeps/193,792 vehicle boxes to navhard stage2 (76 logs/225 segs/5,462 scenes) + synthetic night")
    print("  night: 10,982/12,146 navtest (90.4%), 5,672/5,912 navhard, 188/225 pairs; FID 87.0 vs 98.8 optical; camera-only loss 5.4-6.2 vs C+L 1.9-2.9")
    print("  paired DD C->C+L day +1.4 PDMS/+1.3 EPDMS navtest & +3.8 navhard; night +4.7/+4.4 navtest; tight roads +3.1 EPDMS, far boundary 1.42->1.05m")
    print("  FuseDrive 65M C+L: day PDMS93.2/EPDMS91.4, night 90.9/89.6, mean 92.1/90.5; navhard day S1/S2/EPDMS 82.2/62.5/51.2, night 79.2/59.6/47.9")
    print("  w/o LiDAR ablation 92.5->91.9 PDMS (DAC fail 210->227); NAVSIM-only/non-CARLA/3C+LiDAR/not 6V/radar/S5; sensor-modality watchlist")


if __name__ == "__main__":
    main()
