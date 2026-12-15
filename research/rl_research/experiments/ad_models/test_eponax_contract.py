#!/usr/bin/env python3
"""CPU-only EponaX paper/repo/license/contract check.

Reads local snapshot of arXiv 2611.35081v1 + GarlicBa/EponaX project page snapshot at commit 2918617e.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/eponax")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    package = json.loads((REPO / "package.json").read_text())
    bench = (REPO / "app/benchmark-data.ts").read_text()
    pub = (REPO / "app/publication.ts").read_text()
    manifest = json.loads((REPO / "app/demo-manifest.json").read_text())

    # Paper / license.
    assert d["model"] == "EponaX"
    assert d["title"] == "EponaX: Recipes for Training and Deploying World-Action Models in the Real World"
    assert d["arxiv"] == "2611.35081" and "Technical Report" in d["version"]
    assert "no conference/venue" in d["venue"]
    assert len(d["authors"]) == 15 and d["authors"][0] == "Mingxiao Li"
    assert "Horizon Robotics" in d["affiliations"] and "Anyverse" in d["affiliations"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "no LICENSE" in d["license"]["repo"]
    assert "92.5" in abstract and "48.3" in abstract and "10 Hz" in abstract and "240 km" in abstract

    # Repo is project page only, no license/code/weights.
    assert audit["repo"] == "GarlicBa/EponaX"
    assert audit["commit"] == "2918617e5196b3e7f7014a229e3ea9a2b9ad6a5b"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] is None and not (REPO / "LICENSE").exists()
    assert audit["repo_size_kb"] == 1085050 and audit["stargazers"] == 19 and audit["forks"] == 0
    assert audit["tree_file_count"] == 485
    assert audit["code_available"] is False and d["code"]["available"] is False
    assert audit["release_scope"]["model_code"] is False and audit["release_scope"]["weights_in_repo"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert not list(REPO.rglob("*.py"))
    assert package["name"] == "eponax" and package["dependencies"]["react"] == "19.2.6"
    assert package["devDependencies"]["vite"] == "6.4.1"
    assert "Project page" in readme and "All videos, maps, figures and replay data are included" in readme
    assert "Gh-pages" not in readme and "gh-pages" in readme
    assert len(manifest) == 41
    assert any("video" not in x for x in manifest if x.get("id") == "city_10")
    assert "Paper" in pub and "https://arxiv.org/abs/2611.35081" in pub
    assert "https://huggingface.co/papers/2611.35081" in pub
    assert "weights" not in pub.lower() and "github.com/GarlicBa" not in pub
    assert "EponaX" in bench and "91.9" in bench and "92.5" in bench and "91.1" in bench and "91.8" in bench
    assert '"combined": 48.3' in bench and '"L2": [0.47, 0.81, 1.26, 0.85]' in bench
    assert '"Bench2Drive": {"L2": [0.57, 1.13, 1.83, 1.18]' in bench

    # Method contract.
    m = d["method"]
    assert "Qwen3-VL 2B" in m["backbone"] and "28 layers" in m["backbone"]
    assert "3.1B" in m["backbone"] and "2.4B" in m["backbone"]
    assert "Three historical observations" in m["input"] and "six camera views" in m["input"]
    assert "no LiDAR/radar" in m["input"] and "omits direct current ego action" in m["input"]
    assert "2048 tokens" in m["multi_view_tokenization"] and "512 tokens" in m["multi_view_tokenization"]
    assert "10,240 -> 640" in m["multi_view_tokenization"] or "10,240" in m["multi_view_tokenization"]
    assert "67.7M" in m["multi_view_tokenization"] and "104.4M" in m["multi_view_tokenization"]
    assert "9 navigation tokens" in m["navigation"] and "Qwen3.6 35B" in m["navigation"]
    assert "N=1163" in m["sequence"]
    assert "35K hours" in m["training_world_action_pretraining"] and "1024 NVIDIA H20" in m["training_world_action_pretraining"]
    assert "562.0M" in m["training_world_action_pretraining"] and "109.4M" in m["training_world_action_pretraining"] and "58.0M" in m["training_world_action_pretraining"]
    assert "TrajDiT" in m["planner"] and "TrajLoop" in m["planner"] and "R=5" in m["planner"]
    assert "Flow-GRPO" in m["navsim_adaptation"] and "G=8" in m["navsim_adaptation"]
    assert "two parallel inference replicas on two NVIDIA RTX 5090 GPUs" in m["deployment"]
    assert "10 Hz" in m["deployment"]

    # Results.
    met = d["metrics"]
    v1 = met["navsim_v1_navtest"]
    assert v1["SFT_PDMS"] == 91.9 and v1["FlowGRPO_PDMS"] == 92.5
    assert v1["FlowGRPO_submetrics"] == {"NC": 99.3, "DAC": 98.9, "EP": 85.7, "TTC": 97.6, "Comfort": 100.0}
    v2 = met["navsim_v2_navtest"]
    assert v2["SFT_EPDMS"] == 91.1 and v2["FlowGRPO_EPDMS"] == 91.8
    assert v2["FlowGRPO_submetrics"] == {"NC": 99.3, "DAC": 98.6, "DDC": 99.8, "TLC": 99.9, "EP": 88.0, "TTC": 99.0, "LK": 98.6, "HC": 98.4, "EC": 83.1}
    nh = met["navsim_v2_navhard"]
    assert nh["combined_EPDMS"] == 48.3
    assert nh["stage1_submetrics"] == {"NC": 98.4, "DAC": 93.6, "DDC": 99.6, "TLC": 100.0, "EP": 84.8, "TTC": 98.4, "LK": 97.8, "HC": 97.8, "EC": 72.9}
    assert nh["stage2_submetrics"] == {"NC": 85.9, "DAC": 79.6, "DDC": 89.2, "TLC": 98.7, "EP": 85.7, "TTC": 81.8, "LK": 50.7, "HC": 96.4, "EC": 65.3}
    z = met["zero_shot_transfer"]
    assert z["nuScenes_val_150_scenes"]["L2_avg_m"] == 0.85 and z["nuScenes_val_150_scenes"]["collision_avg_pct"] == 0.05
    b2d = z["Bench2Drive_CARLA_transfer_open_loop"]
    assert b2d["L2_avg_m"] == 1.18 and b2d["collision_avg_pct"] == 1.33
    assert "NOT closed-loop DS/SR" in b2d["note"]
    rv = met["real_vehicle_shanghai"]
    assert rv["total_interventions"] == 64 and rv["safety_related_interventions"] == 12
    assert rv["traffic_light_interventions"] == 24 and rv["traffic_light_encounters"] == 570
    assert rv["routes"]["R1"]["interventions"] == 18 and rv["routes"]["R1"]["safety_interventions_per_100km"] == 10.3
    assert rv["routes"]["R2"]["safety_interventions_per_100km"] == 3.4 and rv["routes"]["R4"]["safety_interventions_per_100km"] == 3.3
    ab = met["ablations"]
    assert ab["ego_action_input"]["without_ego_action_deployed"]["R1_interventions"] == 8
    assert ab["ego_action_input"]["with_ego_action"]["R1_interventions"] == 63
    assert ab["block_wise_injection"]["all_28_layers"]["R1_interventions"] == 9
    assert ab["block_wise_injection"]["last_layer_only"]["R1_interventions"] == 76
    assert ab["long_horizon_prediction"]["sampled_1_20s"]["navigation_pct"] == 96.0
    assert ab["planner_modules_PDMS"] == {"TrajDiT_base": 91.1, "plus_TrajLoop": 91.4, "plus_TrajAE": 91.9}

    # Audit / compatibility.
    f = d["code_audit_findings"]
    assert "static project-page website" in f["repo_is_project_page_only"]
    assert "no LICENSE" in f["repo_is_project_page_only"]
    assert "app/benchmark-data.ts" in f["project_page_data_matches_paper"]
    assert "41 demo drives" in f["project_page_data_matches_paper"]
    assert "OpenStreetMap" in f["license_third_party"] and "ODbL" in f["license_third_party"]
    assert "No official model code/weights" in f["no_model_release"]
    assert "not S7 fixed-rig 6V" in f["sensor_contract"]
    assert "R1 10.3/100km" in f["real_vehicle_caveats"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("no model code/weights/checkpoints" in x for x in comp["blockers"])
    assert any("2x RTX5090" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "未实测" in d["notes"][-1]
    assert "project page only" in source.lower()

    print("OK: EponaX paper/repo/license/contract check (CPU only).")
    print("  arXiv 2611.35081v1 Technical Report (31 pages, CC BY 4.0, no venue; Horizon Robotics + collaborators)")
    print("  Qwen3-VL-2B 28-layer backbone 3.1B total/2.4B deployed; 3 history frames x 6 cams + 9 nav tokens; front 512 + surround 640 tokens = 1163/frame")
    print("  Training 35K h video on 1024 H20 with future RGB/depth/semantics heads (off at deploy); WALT AE + TrajDiT 5 steps + TrajLoop 28 layers")
    print("  NAVSIM v1 91.9/92.5 PDMS, v2 navtest 91.1/91.8 EPDMS, navhard 48.3; nuScenes 0.85m/0.05%; Bench2Drive open-loop 1.18m/1.33% (not DS/SR)")
    print("  Onboard 2x RTX5090 10Hz ~240km Shanghai 4 routes, 64 interventions, 12 safety-related (~5/100km pooled; R1 10.3); repo static project page only, no LICENSE/code/weights; method watchlist")


if __name__ == "__main__":
    main()
