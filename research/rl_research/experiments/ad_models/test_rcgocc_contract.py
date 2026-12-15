#!/usr/bin/env python3
"""CPU-only RCGOcc paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/rcgocc")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "RCGOcc" and d["arxiv"] == "2612.21626"
    assert "v1" in d["version"] and "15 pages" in d["version"] and "AAAI 2027" in d["version"]
    assert "AAAI 2027" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Geunju Baek"
    assert d["affiliations"] == ["Seoul National University, Seoul, Republic of Korea"]
    assert "nonexclusive" in d["license"]["paper"]
    assert "no public code/weights/project link" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "AAAI 2027" in audit["paper_venue"]
    assert "38.4 SC IoU" in audit["notes"] and "radar" in audit["notes"].lower()
    assert "38.4" in abstract and "25.8" in abstract and "47.0" in abstract
    assert "no public repo/code/weights" in source.lower() or "no code/weights" in source.lower()
    assert "OmniHD-Scenes" in source and "Occ3D-nuScenes" in source
    assert "<=4" in source or "≤4" in source or "radar ≤4" in source
    assert "not planner" in source.lower() or "perception-only" in source.lower()

    m = d["metrics"]
    om = m["omniHD_scenes_test"]
    assert om["RCGOcc_multi_frame"]["SC_IoU"] == 38.4
    assert om["RCGOcc_multi_frame"]["mIoU"] == 25.8
    assert om["RCGOcc_multi_frame"]["FPS"] == 7.4
    assert om["RCGOcc_S_single_frame"]["SC_IoU"] == 35.1
    assert om["RCGOcc_S_single_frame"]["mIoU"] == 23.0
    assert om["RCGOcc_S_single_frame"]["FPS"] == 8.5
    assert m["adverse_night_rain_omniHD"]["RCGOcc_mIoU"] == 24.1
    assert m["occ3d_nuScenes_conventional_radar"]["RCGOcc_multi_frame"] == {"mIoU": 47.0, "IoU": 76.5}
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["perception_only"] is True and comp["radar_count_exceeds_s7_limit"] is True
    assert comp["code_available"] is False
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: RCGOcc paper/license/contract check (CPU only).")
    print("  arXiv 2612.21626v1 (2026-12-14, 15 pages, cs.CV; arXiv nonexclusive-distrib 1.0; accepted AAAI 2027; Seoul National University)")
    print("  paper-only: no code/weights/project URL found; OmniHD-Scenes/Occ3D-nuScenes not downloaded; no local GPU/CARLA")
    print("  SGS scale-aware Gaussian splitting + MSS multi-scale splatting ([4,2,1,1]m; Ks=[2,4,6,6]/Kl=[2,3,5,5]) + GTM velocity-aligned group-wise temporal merge (past 8 frames)")
    print("  OmniHD-Scenes test (6 cameras+6 4D radars): 38.4 SC IoU/25.8 mIoU @7.4 FPS RTX4090 (+4.4/+4.0 over Doracamom); single-frame 35.1/23.0 @8.5 FPS")
    print("  night/rain OmniHD 35.7 SC IoU/24.1 mIoU (+3.5/+3.8 over MetaOcc/Doracamom); Occ3D-nuScenes (6cam+5 radars) mIoU47.0/IoU76.5 (+1.7 over strongest)")
    print("  5/6 radars exceed S7 official radar<=4 limit; perception-only 3D occupancy not planner; no CARLA fixed-rig 6V/S5; radar-camera perception watchlist")


if __name__ == "__main__":
    main()
