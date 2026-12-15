#!/usr/bin/env python3
"""CPU-only MomWorld paper/code/license/contract check.

Reads local snapshot of modaxiansheng/MomWorld commit 71c9bdf8 + navsim overlay docs.
No weights, model import, GPU or CARLA run.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/momworld")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    manifest = json.loads((REPO / "navsim/RELEASE_MANIFEST.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    nav_readme = (REPO / "navsim/README.md").read_text()
    results = (REPO / "navsim/RESULTS.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    nav_license = (REPO / "navsim/LICENSE").read_text()
    cfg = (REPO / "navsim/navsim/agents/momworld/momworld_config.py").read_text()
    features = (REPO / "navsim/navsim/agents/momworld/momworld_features.py").read_text()
    agent = (REPO / "navsim/navsim/agents/momworld/momworld_agent.py").read_text()
    eval_cfg = yaml.safe_load(
        (REPO / "navsim/navsim/planning/script/config/common/agent/momworld_gtrs_dense_vov_eval.yaml").read_text()
    )
    example_cfg = (REPO / "open_loop/projects/configs/MomWorld_current_ego_6s_example.py").read_text()

    assert d["model"] == "MomWorld" and d["arxiv"] == "2609.33737"
    assert "v2 (2026-09-30" in d["version"]
    assert "Under Review" in d["venue"] and "not accepted" in d["venue"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Ziying Song"
    assert any("Nanyang" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "CC BY 4.0"
    assert d["license"]["repo_root"].startswith("MIT")
    assert d["license"]["navsim_overlay"] == "Apache-2.0"
    assert license_text.lstrip().startswith("MIT License")
    assert nav_license.lstrip().startswith("Apache License")
    assert audit["github_license"].startswith("MIT")
    assert audit["commit"].startswith("71c9bdf8")
    assert d["code"]["commit"].startswith("71c9bdf8")
    assert audit["repo_size_kb"] == 2191 and audit["stargazers"] == 4

    # Release caveats: main branch prototype not paper-final; checkpoint withheld.
    assert "Code status" in readme
    assert "not yet the exact paper-final implementation" in readme
    assert "not all present in the current nuScenes code" in readme
    assert "not claimed by this branch" in readme
    assert "substantive 6-second nuScenes MomWorld prototype" in readme
    assert "overlay" in nav_readme.lower()
    assert "vendor the full" in nav_readme and "NAVSIM devkit" in nav_readme
    assert "NAVTRAIN" in nav_readme
    assert "apache license 2.0" in nav_readme.lower()
    assert manifest["tests"] == {"focused_regressions": 27, "passed": 27}
    assert manifest["checkpoint"]["included"] is False
    assert manifest["checkpoint"]["sha256"] == "4201d129bfb3a5e00025a12d7921d3280d298c301a5b99f4bcfbd466521e8592"
    assert manifest["source_revision"] == "8953f3acd1ff83bce4ebd83f330742c2396f6b5d"
    assert d["code"]["release_state"]["checkpoint_included"] is False
    assert d["code"]["release_state"]["checkpoint_sha256"] == manifest["checkpoint"]["sha256"]
    assert "not included" in source.lower() or "checkpoint" in source.lower()

    # Method/config contract.
    assert d["architecture"]["navsim_input"]["cameras"] == 2
    assert d["architecture"]["navsim_input"]["lidar_sweeps"] == 4
    assert d["architecture"]["navsim_input"]["image_resolution"] == [2048, 512]
    assert d["architecture"]["navsim_input"]["trajectory_sampling"] == {
        "time_horizon_s": 4.0, "interval_length_s": 0.1, "steps": 40
    }
    assert "world_future_steps: int = 40" in cfg
    assert "world_agent_steps: int = 8" in cfg
    assert "world_dt: float = 0.1" in cfg
    assert "world_flow_steps: int = 4" in cfg
    assert "momentum_persistence_init: float = 0.9" in cfg
    assert "scene_change_accel_threshold: float = 3.0" in cfg
    assert "rule_enabled: bool = False" in cfg
    assert 'rule_protocol: str = "v2"' in cfg
    assert "class MomWorldAgent" in agent
    assert "def compute_targets" in features
    assert "world_agent_states" in features and "world_agent_masks" in features
    assert eval_cfg["_target_"] == "navsim.agents.momworld.momworld_agent.MomWorldAgent"
    c = eval_cfg["config"]
    assert c["vocab_size"] == 16384
    assert c["seq_len"] == 2 and c["lidar_seq_len"] == 4
    assert c["camera_width"] == 2048 and c["camera_height"] == 512
    assert c["backbone_type"] == "vov"
    assert c["world_future_steps"] == 40 and c["world_dt"] == 0.1
    assert c["world_flow_steps"] == 4
    assert c["momentum_persistence_init"] == 0.9
    assert c["trajectory_sampling"]["time_horizon"] == 4
    assert c["trajectory_sampling"]["interval_length"] == 0.1
    assert "use_current_ego_status=True" in example_cfg
    assert "zero-init" in source.lower() or "zero-initialized" in source.lower()
    assert "no trained adapter" in d["architecture"]["nuscenes_prototype"]

    # Results: paper-reported vs verified NAVSIM overlay.
    p = d["metrics"]["paper_reported"]
    assert p["nuscenes_6s"]["avg_l2_m"] == 1.17
    assert p["nuscenes_6s"]["momad_avg_l2_m"] == 1.42
    assert p["nuscenes_6s"]["avg_collision_pct"] == 0.79
    assert p["nuscenes_6s"]["momad_avg_collision_pct"] == 0.90
    assert p["nuscenes_6s"]["tpc_avg_m"] == 1.19
    assert p["nuscenes_6s"]["fps_rtx4090"] == 7.2
    assert p["navsim_v1_navtest_pdms"] == 90.2
    assert p["navsim_v2_navtest_epdms"] == 90.1
    assert p["navsim_v2_navhard_epdms"] == 42.8
    b = p["bench2drive_220"]
    assert b["ds"] == 74.07 and b["sr_pct"] == 50.0
    assert b["efficiency"] == 198.87 and b["comfort"] == 20.43
    assert b["multi_ability_mean"] == 55.07
    assert "below HiP-AD" in b["note"]
    v = d["metrics"]["navsim_overlay_verified"]
    assert v["navsim_v1_navtest"]["pdms"] == 0.9020463636307717
    assert v["navsim_v1_navtest"]["scenarios"] == 12146
    assert v["navsim_v2_navtest"]["epdms"] == 0.9010545135192526
    assert v["navsim_v2_navtest"]["scenarios"] == 11989
    assert v["navsim_v2_navhard_result1"]["combined"] == 0.4277559497825215
    assert v["navsim_v2_navhard_result1"]["scenarios"] == 5912
    assert v["navsim_v2_navhard_post_paper"]["combined"] == 0.4281794504595703
    assert v["navsim_v2_navhard_post_paper"]["pair_consistency_fraction"] == 0.1
    assert "0.9020463636307717" in results and "0.9010545135192526" in results
    assert "0.4277559497825215" in results and "0.4281794504595703" in results
    assert manifest["results"]["navsim_v1_navtest"]["scenarios"] == 12146
    assert "0.9020463636307717" in nav_readme or "0.9020463636" in nav_readme

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code_released"] is False
    assert any("2 camera frames" in x for x in comp["blockers"])
    assert any("checkpoint excluded" in x for x in comp["blockers"])
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "Under Review" in source and "not accepted" in source
    assert "MomWorld" in abstract and "12.2%" in abstract
    assert "no local gpu/carla" in d["notes"][-1].lower() or "no carla local" in d["notes"][-1].lower()

    print("OK: MomWorld paper/code/license/contract check (CPU only).")
    print("  arXiv 2609.33737v2 (Under Review, CC BY 4.0); repo MIT root commit 71c9bdf8; navsim overlay Apache-2.0")
    print("  main branch 6s nuScenes prototype NOT paper-final; checkpoint withheld (sha published); no B2D code")
    print("  NAVSIM: 2 cams 2048x512 + 4 LiDAR sweeps, 40 steps @0.1s, 16384 vocab, MoFlow 4 Euler steps")
    print("  results: v1 0.902046 PDMS, v2 navtest 0.901055 EPDMS, navhard 0.427756/0.428179; paper B2D 74.07/50.00")
    print("  fixed-rig 6V incompatible; no local weights/GPU/CARLA; method watchlist")


if __name__ == "__main__":
    main()
