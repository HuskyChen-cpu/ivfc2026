#!/usr/bin/env python3
"""CPU-only DriveVA paper/code/license/B2D-mode check.

Reads local snapshot of xiaomi-mlab/DriveVA (commit a6e6b225) + FACTS.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/driveva")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    b2d_cfg = yaml.safe_load((REPO / "examples/wanvideo/driveva_infer/configs/bench2drive.yaml").read_text())
    nav_cfg = yaml.safe_load((REPO / "examples/wanvideo/driveva_infer/configs/navsim_v1.yaml").read_text())
    infer_b2d = (REPO / "examples/wanvideo/driveva_infer/infer_bench2drive.py").read_text()
    b2d_metrics = (REPO / "examples/wanvideo/driveva_infer/b2d_planning_metrics.py").read_text()
    b2d_sh = (REPO / "examples/wanvideo/driveva_infer/scripts/infer_bench2drive.sh").read_text()

    assert d["model"] == "DriveVA"
    assert d["arxiv"] == "2604.04198"
    assert "v2 (2026-07-01" in d["version"]
    assert "ECCV 2026" in d["venue"]
    assert any("Twente" in a for a in d["affiliations"])
    assert any("Xiaomi EV" in a for a in d["affiliations"])
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"]
    assert d["license"]["conflict"].startswith("repo Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert audit["github_license"] == "Apache-2.0"
    assert "CC BY-NC-ND 4.0" in audit["paper_license"]
    assert audit["commit"].startswith("a6e6b225")
    assert audit["repo_also_contains"].startswith("UNIVERSE")
    assert d["code"]["also_contains_universe"] is True

    assert d["weights"]["released_per_readme"] is True
    assert d["weights"]["downloaded"] is False
    assert d["weights"]["hf_metadata_verified"] is False
    assert "mengmengliu1998/DriveVA" in readme
    assert "Wan-AI/Wan2.2-TI2V-5B" in readme
    assert "DriveVA.safetensors" in readme and "pdms90_9.safetensors" in readme
    assert "UNIVERSE" in readme

    arch = d["architecture"]
    assert "Wan2.2-TI2V-5B" in arch["backbone"]
    assert "jointly" in arch["decoder"]
    assert arch["inference_steps_paper"] == 2
    assert arch["inference_steps_config_default"] == 3
    for dep in ("torch>=2.0.0", "diffusers", "transformers", "peft", "safetensors", "nuscenes-devkit", "shapely>=2.0.0"):
        assert dep in reqs, dep

    ic = d["input_contract"]
    assert ic["cameras"] == 1 and ic["resolution_hw"] == [832, 480]
    assert ic["lidar"] is False and ic["fixed_rig_6v"] is False
    assert ic["paper_history_frames"] == 4 and ic["paper_future_frames"] == 8
    assert ic["config_num_history_frames"] == 5
    assert ic["config_navsim_num_future_frames"] == 10
    assert ic["config_b2d_num_future_frames"] == 8
    assert ic["config_model_future_frames"] == 8

    def cfgval(cfg, key):
        v = cfg[key]
        return v["default"] if isinstance(v, dict) and "default" in v else v

    # Actual eval config values (and paper-vs-config difference).
    assert b2d_cfg["HEIGHT"] == 480 and b2d_cfg["WIDTH"] == 832
    assert cfgval(b2d_cfg, "TARGET_FPS") == 2
    assert cfgval(b2d_cfg, "NUM_HISTORY_FRAMES") == 5
    assert cfgval(b2d_cfg, "NUM_FUTURE_FRAMES") == 8
    assert cfgval(b2d_cfg, "MODEL_FUTURE_FRAMES") == 8
    assert cfgval(b2d_cfg, "NUM_INFERENCE_STEPS") == 3
    assert "b2d_infos_val.pkl" in b2d_cfg["B2D_ANN_FILE"]["default"]
    assert b2d_cfg["COMPUTE_PLANNING_METRICS"] == 1
    assert nav_cfg["HEIGHT"] == 480 and nav_cfg["WIDTH"] == 832
    assert cfgval(nav_cfg, "TARGET_FPS") == 2
    assert cfgval(nav_cfg, "NUM_HISTORY_FRAMES") == 5
    assert cfgval(nav_cfg, "NUM_FUTURE_FRAMES") == 10
    assert cfgval(nav_cfg, "MODEL_FUTURE_FRAMES") == 8
    assert cfgval(nav_cfg, "NUM_INFERENCE_STEPS") == 3
    assert cfgval(nav_cfg, "INFER_TRAJECTORY_ONLY") == 1
    assert "pdms90_9.safetensors" in b2d_cfg["FULL_CKPT"]
    assert "torchrun" in b2d_sh or "python" in b2d_sh

    # Bench2Drive code computes open-loop L2/collision planning metrics, not closed-loop DS/SR.
    assert "Compute Bench2Drive planning metrics (L2/collision) when annotation fields are available." in infer_b2d
    assert "compute_planning_metrics_for_scene" in infer_b2d
    assert "b2d_planning_metrics" in infer_b2d
    for key in ("plan_L2_1s", "plan_L2_2s", "plan_L2_3s", "plan_L2_avg",
                "plan_obj_box_col_1s", "plan_obj_box_col_2s", "plan_obj_box_col_3s", "plan_obj_box_col_avg"):
        assert key in b2d_metrics, key
    assert "success_rate" not in b2d_metrics.lower()
    assert "driving_score" not in b2d_metrics.lower()
    assert "RouteParser" not in infer_b2d
    assert "LeaderboardEvaluator" not in infer_b2d
    assert d["output_contract"]["b2d_eval_kind"].startswith("open-loop planning metrics")
    assert d["compatibility"]["car_la_b2d_closed_loop"] is False
    assert d["compatibility"]["s7_direct_dropin"] is False

    m = d["metrics"]
    assert m["navsim_v1"]["pdms"] == 90.9
    assert m["navsim_v1"]["nc"] == 99.2 and m["navsim_v1"]["dac"] == 97.5
    assert m["navsim_v1"]["ttc"] == 98.7 and m["navsim_v1"]["ep"] == 83.5
    assert m["nuscenes_zero_shot"]["avg_l2_m"] == 0.84
    assert m["nuscenes_zero_shot"]["avg_collision_pct"] == 0.06
    b2 = m["bench2drive_zero_shot_open_loop"]
    assert b2["avg_l2_m"] == 1.33 and b2["avg_collision_pct"] == 1.79
    assert "NOT closed-loop DS/SR" in b2["metric_type"]
    assert "open-loop planning metrics" in source and "closed-loop" in source and "not" in source
    assert "90.9 PDM" in abstract or "90.9" in abstract
    assert "Bench2Drive built on CARLA" in abstract

    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["single_front_camera"] is True
    assert any("license conflict" in x for x in c["blockers"])
    assert any("open-loop" in x for x in c["blockers"])
    assert "no construction/work-zone evaluation" in c["s5_relation"]

    print("OK: DriveVA paper/code/license/B2D-mode check (CPU only).")
    print("  ECCV 2026; arXiv 2604.04198v2; paper CC BY-NC-ND 4.0 vs repo Apache-2.0")
    print("  Wan2.2-TI2V-5B; single front 832x480; NAVSIM PDMS 90.9; nuScenes 0.84m/0.06%")
    print("  B2D numbers are open-loop planning L2 1.33m/collision 1.79% on validation annotations")
    print("  code b2d_planning_metrics only L2/plan_obj_box_col; no closed-loop DS/SR")
    print("  paper 4 history/8 future/2 steps vs eval configs 5 history/10 or 8 future/3 steps")
    print("  not 6V/CARLA closed-loop; HF weights unverified; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
