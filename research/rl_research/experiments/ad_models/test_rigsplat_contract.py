#!/usr/bin/env python3
"""CPU-only RigSplat paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/rigsplat")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "RigSplat" and d["arxiv"] == "2612.17894"
    assert "v1" in d["version"] and "2026-12-11" in d["version"] and "26 pages" in d["version"]
    assert "14 figures" in d["version"] and "20 tables" in d["version"] and "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 5 and d["authors"][0] == "Tung Phan-Minh" and d["authors"][-1] == "Benjamin Snyder"
    assert d["affiliations"] == ["General Motors"]
    assert "nonexclusive" in d["license"]["paper"]
    assert "no public repo/code" in d["license"]["repo"]
    assert "will release" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "2.22" in abstract and "0.17" in abstract and "0.59" in abstract
    assert "SplatAD" in source and "PandaSet" in source and "Argoverse 2" in source and "nuScenes" in source
    assert "no planner/S5" in source or "No S5" in source or "no S5" in source or "not S5" in source
    assert "CARLA" in source and "6" in source

    m = d["metrics"]
    sb = m["splatad_benchmark_30_scenes"]
    assert sb["PandaSet"]["RigSplat_PSNR"] == 27.78 and sb["PandaSet"]["SplatAD_plus_PSNR"] == 27.61
    assert sb["PandaSet"]["delta_PSNR_dB"] == 0.17
    assert sb["Argoverse2"]["RigSplat_PSNR"] == 30.48 and sb["Argoverse2"]["SplatAD_plus_PSNR"] == 29.89
    assert sb["Argoverse2"]["delta_PSNR_dB"] == 0.59
    assert sb["nuScenes"]["RigSplat_PSNR"] == 31.86 and sb["nuScenes"]["SplatAD_plus_PSNR"] == 29.63
    assert sb["nuScenes"]["delta_PSNR_dB"] == 2.22
    ap = m["pose_accuracy"]
    assert "0.93-1.91" in ap["nuScenes_lidar_residual_mrad"] and "11.03 -> 7.48" in ap["held_out_lidar_point_to_plane_cm"]
    assert "90-91%" in ap["CARLA_synthetic_check"] and "95-96%" in ap["CARLA_synthetic_check"]
    assert "6 CARLA scenes" in ap["CARLA_synthetic_check"]
    ab = m["ablations_and_perception"]
    assert ab["rig_refinement_vs_per_image_dB"] == 0.32 and ab["rig_vs_none_dB"] == 1.07
    assert "4.8-9.3" in ab["downstream_detectors"] and "1.2-4.9" in ab["downstream_detectors"]
    assert "0.575" in ab["radar"] and "0.554" in ab["radar"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["carla_synthetic_validation"] is True
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["multi_sensor_simulation"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: RigSplat paper/license/contract check (CPU only).")
    print("  arXiv 2612.17894v1 (2026-12-11, 26 pages/14 figures/20 tables, cs.CV/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; General Motors)")
    print("  paper-only: no repo/code; nuScenes poses/eval protocol promised future release, no URL (GitHub search 0); datasets/weights not downloaded")
    print("  dynamic 3DGS multi-sensor simulator: shared rig SE(3) motion + camera/lidar mountings + KISS-ICP/BA init + radar decoder (scene/rig frozen)")
    print("  SplatAD 30 scenes PSNR 27.78/30.48/31.86 vs SplatAD+ 27.61/29.89/29.63: +0.17/+0.59/+2.22 dB (10/10 each; vs SplatAD reprod +0.70/+1.33/+3.55)")
    print("  CARLA 6 synthetic scenes: removes 90-91% mounting rotation error/95-96% drift, beats per-image all 6; not CARLA closed-loop")
    print("  lidar detectors +4.8-9.3 NDS within 30m; camera detector +1.2-4.9 NDS; radar F1 0.575 vs NeuRadar 0.554; 0.033 F1 from static map")
    print("  hand-tuned pose steps/rigid rig ignores vibration/radar new viewpoints untested; no S7 6V+radar/LiDAR/S5; multi-sensor sim/calibration watchlist; 未实测")


if __name__ == "__main__":
    main()
