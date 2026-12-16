#!/usr/bin/env python3
"""CPU-only WorldOcc paper/HTML metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/worldocc")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "WorldOcc"
    assert d["title"] == "WorldOcc: A Real-Time Occupancy Simulator Towards Closed-Loop Evaluation with Diverse and Learnable Traffic Behaviors"
    assert d["arxiv"] == "2611.36881"
    assert "v1" in d["version"] and "2026-11-27" in d["version"] and "cs.AI only" in d["version"]
    assert "no comments/journal reference" in d["version"]
    assert "28 numbered tables/13 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert "paper-only no public code/weights/data" in d["version"]
    assert "code prepared for release/Code will be released" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Cong Feng" and d["authors"][-1] == "Xianglong Liu"
    assert "Harbin Institute of Technology" in d["affiliations"]
    assert "Zhongguancun Laboratory" in d["affiliations"] and "Beihang University" in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no public repo/project/code/weights/data URL" in d["license"]["repo"]
    assert "Code is prepared for release" in d["license"]["repo"]
    assert "Code will be released" in d["license"]["repo"]
    assert "GitHub exact-title search 0" in d["license"]["repo"]
    assert "no root LICENSE verified" in d["license"]["repo"]
    assert "policy-scene disentangled architecture" in d["license"]["deps"]
    assert "Ego Warp-Recenter" in d["license"]["deps"] and "Actor Erase-Print" in d["license"]["deps"]
    assert "PPO RL actor+critic 91K params" in d["license"]["deps"]
    assert "Occ3D-nuScenes 150 scenes/6,019 frames/2Hz" in d["license"]["deps"]
    assert "CARLA-SC generator-composition fidelity" in d["license"]["deps"]
    assert "no sensor-level rendering/perception evaluation" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only HTML/abs metadata audit" in d["code"]["release_scope"]
    assert "snapshot 4 metadata files" in d["code"]["release_scope"]
    assert "no code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public code/weights/checkpoints found" in d["weights"]["available"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["project_page"] is None and audit["repo_license"].startswith("no public repo/code/weights/data found")
    assert audit["paper_tables"] == 28 and audit["paper_figures"] == 13
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2611.36881v1" in source and "28 numbered tables/13 figures" in source
    assert "CC BY 4.0" in abstract and "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "WorldOcc 75.1/74.9, 76.1/74.5, 75.8/74.8, 75.4/72.6, 74.5/73.9, Avg 75.6/74.1, FPS 1270" in mr["fidelity_nuscenes_table2"]
    assert "I2-World 49.80/39.73 Avg, 37.0 FPS" in mr["fidelity_nuscenes_table2"]
    assert "DOME 36.36/27.10 Avg, 6.5 FPS" in mr["fidelity_nuscenes_table2"]
    assert "OccWorld 26.63/17.14 Avg, 18.0 FPS" in mr["fidelity_nuscenes_table2"]
    assert "WorldOcc 2Hz 95.44/95.29, 10Hz 92.84/91.65" in mr["fidelity_waymo_table3"]
    assert "I2-World zero-shot 2Hz 52.36/36.38, 10Hz 60.97/43.73" in mr["fidelity_waymo_table3"]
    assert "WorldOcc RL actor policy network+critic 91K params, 1x RTX4090, 0.93M steps" in mr["training_cost_table4"]
    assert "BC 78K params, 1x RTX4090, 300 episodes" in mr["training_cost_table4"]
    assert "DOME spatial-temporal diffusion 32x RTX4090, 2000 epochs" in mr["training_cost_table4"]
    assert "GT-Following human reference" in mr["bench_table5"] and "overall.807" in mr["bench_table5"]
    assert "WorldEngine RLFT" in mr["bench_table5"] and "overall.281" in mr["bench_table5"]
    assert "OccWorld .193/.191/.184/.189, .63/3.18" in mr["bench_table5"]
    assert "ResWorld .034/.035/.035/.034, .35/.40" in mr["bench_table5"]
    assert "IL base .273; RLFT n=1 .293; n=2 .309 (best)" in mr["posttraining_table19"]
    assert "mean IoU 0.983+/-0.005 / mIoU 0.943+/-0.018 vs recorded CARLA-SC 0.988/0.958" in mr["carla_sc_and_transition_tables27_28"]
    assert "1s IoU .9015/mIoU .6697/Lane IoU .8689" in mr["carla_sc_and_transition_tables27_28"]
    assert "20s .8805/.6248/.8307" in mr["carla_sc_and_transition_tables27_28"]
    assert "Occupancy space only; no sensor-level rendering/perception evaluation" in mr["limits"]
    assert "does not model perception errors/sensing uncertainty" in mr["limits"]
    assert "code not released" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["carla_sc_component"] is True
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["occupancy_simulator"] is True and comp["closed_loop_benchmark"] is True
    assert comp["learnable_traffic"] is True and comp["real_time_operator"] is True
    assert comp["occupancy_planner_eval"] is True and comp["s7_candidate"] is False
    assert "Occupancy-only simulator/benchmark" in comp["blockers"][0]
    assert "HTML says code prepared for release/Code will be released" in comp["blockers"][1]
    assert "Does not model perception errors/sensing uncertainty" in comp["blockers"][2]
    assert "Ego Warp-Recenter operator only" in comp["blockers"][3]
    assert "environment/benchmark watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: WorldOcc paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2611.36881v1 (2026-11-27, cs.AI, no comments/journal ref; HTML 28 numbered tables/13 figures; PDF not downloaded; paper CC BY 4.0; Harbin Institute of Technology/Zhongguancun Laboratory/Beihang University; 7 authors)")
    print("  paper-only: no repo/project/code/weights/data URL (HTML says Code is prepared for release/Code will be released); GitHub exact-title search 0; snapshot 4 metadata files; no GPU/Occ3D/nuScenes/Waymo/nuPlan-Occ/CARLA-SC run")
    print("  method: real-time semantic-occupancy closed-loop simulator without learned world model: policy-scene disentangled architecture; error-bounded rigid-operator transition Ego Warp-Recenter + Actor Erase-Print reconstructs occupancy from same-time recorded reference; plug-and-play actor policy network (PPO RL 91K params 1xRTX4090 0.93M steps/BC 78K 300 episodes); iLQR ego 20Hz bicycle; IDM-inspired unicycle actors; WorldOcc-Bench occupancy-planner benchmark with diverse/learnable traffic via frozen I2-tokenizer")
    print("  results (paper HTML, 未实测): Occ3D-nuScenes Avg IoU/mIoU 75.6/74.1 FPS1270 (Ego Warp-Recenter operator) vs I2-World49.80/39.73/37.0FPS, DOME36.36/27.10/6.5FPS, OccWorld26.63/17.14/18.0FPS, DynamicCity30.0/21.6; Occ3D-Waymo 2Hz95.44/95.29, 10Hz92.84/91.65 vs I2-World zero-shot52.36/36.38,60.97/43.73; WorldOcc-Bench overall GT-Following .807, WorldEngine RLFT .281/BC .263, BEV-Planner++ .248, DiffusionDrive .242, OccWorld .189(.63m/3.18%), Ego-MLP .183; RLFT n=2 .309 best vs IL .273; CARLA-SC 16f mean IoU .983±.005/mIoU .943±.018 vs recorded .988/.958; nuPlan-Occ mini 1s .9015/.6697/Lane .8689 to 20s .8805/.6248/.8307")
    print("  caveats: occupancy-only no sensor rendering/perception; GT occupancy input warning/no perception-error model; transition bound not counterfactual/cumulative-drift guarantee; weather outside modality; code not released; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; environment/benchmark watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
