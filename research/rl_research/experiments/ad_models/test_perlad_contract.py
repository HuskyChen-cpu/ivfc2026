#!/usr/bin/env python3
"""CPU-only PerlAD paper/contract check.

No public code/weights found; validates recorded facts from arXiv 2603.14908v1
and RA-L 2026. No CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/perlad")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "PerlAD"
    assert d["arxiv"] == "2603.14908"
    assert "v1 (2026-03-16)" in d["version"]
    assert "IEEE Robotics and Automation Letters" in d["venue"]
    assert "2026-03-07" in d["venue"] and "2026-03-19" in d["venue"]
    assert any("Xiaomi EV" in a for a in d["affiliations"])
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert d["code"]["available"] is False
    assert "GitHub repo search 0" in d["code"]["status"]
    assert d["weights"]["available"] is False and d["weights"]["downloaded"] is False

    a = d["architecture"]
    assert "pseudo-simulation" in a["type"]
    assert "SparseDrive" in a["perception"]
    assert "ResNet-50" in a["perception"] and "6 surround-view cameras" in a["perception"]
    assert "Kpath=8" in a["lateral_planner"] and "Nlat=6" in a["lateral_planner"]
    assert "2 m" in a["lateral_planner"]
    assert "Kspeed=13" in a["longitudinal_planner"] and "12 m/s" in a["longitudinal_planner"]
    assert "G=32" in a["longitudinal_planner"] and "REINFORCE" in a["longitudinal_planner"]
    assert "Kpred=6" in a["prediction_world_model"]
    assert "2 Hz" in a["prediction_world_model"] and "10 Hz" in a["prediction_world_model"]
    assert "8x NVIDIA H20" in a["training"]
    assert a["rewards"]["collision"] == "vehicle -30, pedestrian -50, cone -10"

    ic = d["input_contract"]
    assert ic["cameras"] == 6 and ic["camera_type"] == "surround-view"
    assert ic["lidar_mentioned"] is False and ic["fixed_rig_verified"] is False
    ac = d["action_contract"]
    assert "8 modalities x 6 waypoints" in ac["lateral_path"]
    assert "13 discrete levels" in ac["longitudinal_speed"]
    assert "2 Hz" in ac["agent_prediction"] and "10 Hz" in ac["simulation"]
    assert ac["s7_direct_dropin"] is False

    m = d["metrics"]
    b = m["bench2drive_220"]
    assert b["ds"] == 78.70 and b["sr_pct"] == 57.27
    assert b["efficiency"] == 181.16 and b["comfort"] == 22.37
    assert b["overtaking_pct"] == 75.56 and b["emergency_brake_pct"] == 68.33
    assert b["mean_multi_ability_pct"] == 57.20
    assert b["version_pinned"] is False
    bs = m["baselines_same_table"]
    assert bs["SparseDrive"] == {"ds": 44.54, "sr_pct": 16.71}
    assert bs["Raw2Drive"] == {"ds": 71.36, "sr_pct": 50.24}
    assert bs["TakeAD"] == {"ds": 71.39, "sr_pct": 40.83}
    assert m["dos"]["average_ds"] == 86.83
    assert m["dos"]["dos01"] == 87.71 and m["dos"]["dos04"] == 85.21
    assert m["pwm_counterfactual_collisions"]["pwm"] == "70/200"
    assert m["pwm_counterfactual_collisions"]["vanilla_w_o_action"] == "147/200"
    assert m["dev10_ablation_best"]["ds"] == 74.00

    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["s7_primary_candidate"] is False
    assert "no public code/weights found" in c["blockers"]
    assert "no work-zone/S5 eval" in c["s5_relation"]
    assert "10.29%" in abstract  # 78.70/57.27 are in main table, not abstract
    assert "DS 78.70 / SR 57.27" in source
    assert "No public code" in source or "none found" in source

    print("OK: PerlAD paper/contract check (CPU only).")
    print("  IEEE RA-L 2026 (arXiv 2603.14908v1); CC BY 4.0 paper")
    print("  B2D 220: DS 78.70 / SR 57.27; DOS avg 86.83")
    print("  6-camera SparseDrive backbone; lateral IL 8x6@2m + longitudinal RL 13 speeds<=12m/s")
    print("  vector-space pseudo-sim + reactive PWM; 8xH20 training")
    print("  no public code/weights found; no local model/CARLA/GPU")


if __name__ == "__main__":
    main()
