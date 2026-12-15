#!/usr/bin/env python3
"""CPU-only DriveMoT paper/project-page/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivemot")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "DriveMoT" and d["arxiv"] == "2612.12541"
    assert "v1" in d["version"] and "26 pages" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 8 and d["authors"][0] == "Jiaming Liu"
    assert d["affiliations"] == ["Uber AV Labs"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no public code" in d["license"]["repo"].lower() or "no public code" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public code" in audit["weights_available"] or "none found" in audit["weights_available"]
    assert "91.5" in abstract and "43.9" in abstract and "50.2" in abstract
    assert "no public code" in source.lower() and "Wan2.2-TI2V-5B" in source and "216" in source
    assert "DINOv3" in source and "DVGT-2" in source and "3120" in source

    m = d["metrics"]
    assert m["navtest_v1_pdms"] == {"DriveMoT_Base": 91.5, "DriveMoT_Depth": 92.2, "DriveMoT_DINO": 92.1}
    assert m["navtest_v2_epdms"] == {"DriveMoT_Base": 90.9, "DriveMoT_Depth": 91.3, "DriveMoT_DINO": 91.4}
    assert m["navhard_v2_two_stage_epdms"]["DriveMoT_DINO"] == 41.0
    assert m["navhard_v2_two_stage_epdms"]["DriveMoT_DINO_1000h_PAI"] == 43.9
    assert m["hugsim_zero_shot_closed_loop_hd"]["DriveMoT_DINO"] == 50.2
    assert m["nuscenes_open_loop_zero_shot"]["DriveMoT_DINO_L2_m"] == 0.90
    assert m["latency_h100_b1_3steps_reused"]["ms_decision"] == 216
    assert m["latency_h100_b1_3steps_recomputed"]["ms_decision"] == 302
    assert "3 Euler" in d["method"]["inference"] and "216 ms" in d["method"]["inference"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False and comp["navsim_only"] is True
    assert "watchlist" in comp["s7_role"] and "no work-zone" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveMoT paper/project-page/license/contract check (CPU only).")
    print("  arXiv 2612.12541v1 (2026-12-08, 26 pages, CC BY 4.0, no venue; Uber AV Labs)")
    print("  no public repo/code/weights found; project page links only paper/author pages")
    print("  Wan2.2-TI2V-5B DiT video expert + narrower action expert; training-only DINOv3/depth visual expert (blocks 11,13,15,17,21)")
    print("  5 front frames 480x832 @0.5s + umT5 + ego speed -> 8 future frames + 8 waypoints @0.5s (4s)")
    print("  NAVSIM v1 91.5/92.2/92.1; v2 90.9/91.3/91.4; navhard 39.9/40.5/41.0 (43.9 +1k h); HUGSIM HD 48.3/49.3/50.2")
    print("  H100 3-step reused history 216ms/46.0 TFLOPs; 80k+50k steps batch512; no CARLA/6V/S5; method watchlist")


if __name__ == "__main__":
    main()
