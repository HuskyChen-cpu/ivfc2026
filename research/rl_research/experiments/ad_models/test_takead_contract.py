#!/usr/bin/env python3
"""CPU-only TakeAD paper/license/contract check.

Paper-only snapshot (no public code/weights found); reads FACTS + ABSTRACT/SOURCE.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/takead")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "TakeAD"
    assert d["title"] == (
        "TakeAD: Preference-based Post-optimization for End-to-end Autonomous Driving "
        "with Expert Takeover Data"
    )
    assert d["arxiv"] == "2512.17370"
    assert "v2 (2025-12-22" in d["version"]
    assert "IEEE Robotics and Automation Letters" in d["venue"]
    assert "1738-1745" in d["venue"]
    assert len(d["authors"]) == 12
    assert d["authors"][0] == "Deqing Liu" and d["authors"][1] == "Yinfeng Gao"
    assert d["authors"][-1] == "Dongbin Zhao"
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert any("University of Science and Technology Beijing" in a for a in d["affiliations"])
    assert any("Chang'an" in a for a in d["affiliations"])

    assert "nonexclusive" in d["license"]["paper"]
    assert d["code"]["available"] is False
    assert "no public code/weights found" in d["code"]["status"]
    assert d["weights"]["available"] is False and d["weights"]["downloaded"] is False
    assert not (REPO / "repo_audit.json").exists()

    arch = d["architecture"]
    assert arch["type"].startswith("preference-based post-optimization")
    assert "ResNet-50" in arch["perception"]
    assert "6 surround-view cameras 768x1280" in arch["perception"]
    assert "k=4096" in arch["trajectory_branch"]
    assert "throttle 5, brake 2, steering 9" in arch["control_branch"]
    assert "mean" in arch["ensemble"] and "max" in arch["ensemble"]
    assert "2.5 s" in arch["safety_creeping"] and "0.7" in arch["safety_creeping"]
    assert "Think2Drive" in arch["pretraining"] and "2x A800" in arch["pretraining"]
    assert "PDM-Lite" in arch["takeover_pipeline"]
    assert "0.2" in arch["takeover_pipeline"] and "2 s" in arch["takeover_pipeline"]
    po = arch["post_optimization"]
    assert po["rounds"] == 5
    assert "DAgger" in po["method"] and "SimPO" in po["method"]
    assert "beta=0.1" in po["method"] and "gamma=0.1" in po["method"]
    assert po["training_resources"].startswith("6x A800 total batch 48")
    assert "18 h per round" in po["training_resources"]
    assert po["takeover_samples_per_round"] == [8596, 6106, 5799, 6395, 6078]

    inp = d["input_contract"]
    assert inp["cameras"] == 6
    assert "768x1280" in inp["camera_type"]
    assert "not mentioned" in inp["lidar_radar"]
    assert inp["fixed_rig_verified"] is False
    out = d["output_contract"]
    assert out["trajectory_vocab_k"] == 4096
    assert out["control_bins"] == {"throttle": 5, "brake": 2, "steer": 9}
    assert out["s7_direct_dropin"] is False

    m = d["metrics"]
    b2d = m["bench2drive_220"]
    assert b2d["ds"] == 71.39 and b2d["sr_pct"] == 40.83
    assert b2d["efficiency"] == 193.30 and b2d["comfort"] == 22.89
    assert b2d["avg_l2_m"] == 0.91
    assert b2d["without_post_ds"] == 61.82 and b2d["without_post_sr_pct"] == 25.35
    assert b2d["without_post_efficiency"] == 194.93 and b2d["without_post_comfort"] == 20.40
    assert b2d["without_post_avg_l2_m"] == 0.87
    assert b2d["pdm_lite_privileged"] == {
        "ds": 96.25,
        "sr_pct": 83.49,
        "efficiency": 22.33,
        "comfort": 213.47,
    }
    assert b2d["baselines"]["DriveAdapter"] == {"ds": 64.22, "sr_pct": 33.08}
    assert b2d["baselines"]["DriveTransformer-Large"] == {"ds": 63.46, "sr_pct": 35.01}
    assert b2d["baselines"]["UniAD"] == {"ds": 45.81, "sr_pct": 16.36}
    assert b2d["baselines"]["VAD"] == {"ds": 42.35, "sr_pct": 15.00}
    assert b2d["version_pinned"] is False
    ab = m["multi_ability_pct"]
    assert ab["mean"] == 43.00 and ab["without_post_mean"] == 29.32
    assert ab["pdm_lite_mean"] == 81.16
    assert ab["merging"] == 30.77 and ab["overtaking"] == 35.56
    assert ab["emergency_brake"] == 56.67 and ab["give_way"] == 50.00 and ab["traffic_sign"] == 42.02
    dos = m["dos_zero_shot_ds"]
    assert dos == {
        "dos01_parked_cars": 71.54,
        "dos02_sudden_brake": 79.01,
        "dos03_left_turn": 76.41,
        "dos04_red_light_infraction": 79.71,
        "average": 76.67,
        "without_post_average": 68.17,
    }
    abl = m["ablation"]
    assert abl["control_branch_and_creeping_id1_ds"] == 53.20
    assert abl["id2_mmcb_only_ds"] == 56.28
    assert abl["id3_mmcb_creeping_ds"] == 61.82
    assert abl["trajectory_only_post_id4_ds"] == 64.36
    assert abl["control_only_post_id5_ds"] == 65.19
    assert abl["both_branches_post_id6_ds"] == 65.85
    assert abl["both_branches_post_id6_sr_pct"] == 34.88

    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["s7_primary_candidate"] is False
    assert any("no public code or weights" in x for x in c["blockers"])
    assert any("PDM-Lite" in x for x in c["blockers"])
    assert any("traffic-light state" in x for x in c["blockers"])
    assert any("0.0.4" in x for x in c["blockers"])
    assert "no work-zone/S5 evaluation" in c["s5_relation"]
    assert "not a fixed-rig 6V deployment candidate" in c["s7_relation"]

    assert "TakeAD" in abstract and "Bench2Drive" in abstract
    assert "DAgger" in abstract and "DPO" in abstract
    assert "2512.17370v2" in source and "none found" in source
    assert "DS 71.39 / SR 40.83%" in source
    assert "DOS zero-shot DS avg" in source and "76.67" in source
    assert "PDM-Lite" in source and "no local CARLA/GPU run" in source
    assert "No public code/weights found" in d["notes"][1]

    print("OK: TakeAD paper/license/contract check (CPU only).")
    print("  IEEE RA-L 2026 (Vol.11 Issue 2, pp.1738-1745); arXiv 2512.17370v2; no public code/weights")
    print("  VAD-style ResNet-50 6 cams 768x1280; trajectory k=4096 + reactive control throttle5/brake2/steer9")
    print("  takeover PDM-Lite shadow + 2s interventions; iterative DAgger + SimPO (5 rounds)")
    print("  B2D 220 DS 71.39/SR 40.83% (w/o post 61.82/25.35); DOS zero-shot avg 76.67; multi-ability 43.00")
    print("  not fixed-rig 6V; no CARLA/GPU run; method reference for takeover/preference post-optimization")


if __name__ == "__main__":
    main()
