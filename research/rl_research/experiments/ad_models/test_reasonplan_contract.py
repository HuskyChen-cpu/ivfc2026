#!/usr/bin/env python3
"""CPU-only ReasonPlan paper/code/license/contract check.

Reads local snapshot of Liuxueyi/ReasonPlan commit 62cd39a8 + FACTS.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/reasonplan")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    pyproject = (REPO / "pyproject.toml").read_text()
    agent = (REPO / "team_code/reasonplan_b2d_agent.py").read_text()
    ds_utils = (REPO / "team_code/dataset_utils.py").read_text()
    dataset = (REPO / "llava/dataset/dataset.py").read_text()
    constants = (REPO / "llava/constants.py").read_text()
    pid = (REPO / "team_code/pid_controller.py").read_text()
    train1 = (REPO / "scripts/train_stage1.sh").read_text()
    train2 = (REPO / "scripts/train_stage2.sh").read_text()
    eval_open = (REPO / "scripts/eval_multi.sh").read_text()
    eval_closed = (REPO / "scripts/close_loop/run_evaluation_textdrive.sh").read_text()
    eval_text = (REPO / "llava/eval/eval_text.py").read_text()

    assert d["model"] == "ReasonPlan" and d["arxiv"] == "2505.20024"
    assert "v2 (2025-09-22" in d["version"] and d["venue"] == "CoRL 2025"
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert any("EACON" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "no LICENSE file" in d["license"]["repo"]
    assert audit["github_license"] is None and audit["license_file"] is False
    assert list(REPO.glob("LICENSE*")) == []
    assert "License :: OSI Approved :: Apache Software License" in pyproject
    assert "llava" in pyproject.lower()
    assert audit["commit"].startswith("62cd39a8")
    assert d["code"]["commit"].startswith("62cd39a8")

    # No released ReasonPlan checkpoint; base models only.
    assert d["weights"]["released"] is False
    assert "lmms-lab/llava-next-interleave-qwen-0.5b" in readme
    assert "google/siglip-so400m-patch14-384" in readme
    assert "LiuxyIA/ReasonPlan_PDR" in readme
    assert "CHECKPOINT_DIR=/path/to/your/ckpt" in eval_open
    assert "checkpoint-${step}" in eval_open and "STEPS=(12710)" in eval_open
    assert "TEAM_CONFIG=/path/to/your/checkpoint" in eval_closed
    assert "/path/to/your/" in eval_open and "/path/to/your/" in eval_closed
    assert "checkpoint" in eval_open.lower()

    # Env patch instruction.
    assert "modeling_qwen2.py" in readme
    assert "hidden_states = outputs.hidden_states" in readme
    assert "hidden_states = hidden_states" in readme
    assert "line 1210" in readme
    assert "flash_attn-2.5.8+cu118torch2.3cxx11abiFALSE-cp38-cp38-linux_x86_64.whl" in readme
    assert "torch==2.3.0" in readme
    assert "python=3.8" in readme

    # Metrics.
    m = d["metrics"]
    b2 = m["bench2drive_220_closed_loop"]
    assert b2["ds"] == 64.01 and b2["sr_pct"] == 34.55
    assert b2["efficiency"] == 180.64 and b2["comfort"] == 25.63
    assert b2["merging_pct"] == 37.50 and b2["overtaking_pct"] == 26.67
    assert b2["emergency_brake_pct"] == 33.30 and b2["give_way_pct"] == 40.00
    assert b2["traffic_sign_pct"] == 45.79 and b2["ability_mean_pct"] == 36.66
    assert b2["open_loop_avg_l2"] == 0.61
    bs = m["baselines_same_table"]
    assert bs["MomAD"] == {"ds": 47.91, "sr_pct": 18.11, "eff": 174.91, "comfort": 51.20}
    assert bs["DriveAdapter_star"] == {"ds": 64.22, "sr_pct": 33.08}
    dos = m["dos_zero_shot"]
    assert dos["DOS_01"] == 67.77 and dos["DOS_02"] == 91.65
    assert dos["DOS_03"] == 80.57 and dos["DOS_04"] == 77.85
    assert dos["average_ds"] == 78.02
    assert "16.1" in abstract and "210k" in abstract

    # Agent sensors and hardcoded B2D geometry.
    for cam in ("CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT", "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"):
        assert f"'id': '{cam}'" in agent
    assert "'width': 1600, 'height': 900, 'fov': 70" in agent
    assert "'width': 1600, 'height': 900, 'fov': 110" in agent
    assert "'type': 'sensor.other.imu'" in agent
    assert "'type': 'sensor.other.gnss'" in agent
    assert "'type': 'sensor.speedometer'" in agent
    assert "'id': 'bev'" in agent and "'width': 1024, 'height': 1024" in agent
    assert "sensor.lidar" not in agent.split("def sensors")[1].split("return sensors")[0]
    assert "self.lidar2img = {" in agent and "self.lidar2cam = {" in agent and "self.lidar2ego = np.array" in agent
    assert "1.14251841e+03" in agent  # hardcoded B2D CAM_FRONT lidar2img
    assert d["compatibility"]["fixed_rig_6v"] is False

    # Paper/training 6-image vs online agent front-only discrepancy.
    assert "for value in source_data_dict['images_path'].values():" in dataset
    assert "image = sample_dict['CAM_FRONT']" in ds_utils
    assert "This is a picture taken by a car camera <image>" in ds_utils
    assert "6 surround-view images" in str(d["input_contract"]["paper_image_input"])
    assert "single front image" in d["input_contract"]["online_code_image_input"]
    assert "reasonplan_b2d_agent.py" in d["input_contract"]["hardcoded_b2d_matrices"]

    # Output/control quirks.
    assert "input_data['max_new_tokens'] = 1024" in agent
    assert "input_data['do_sample'] = False" in agent
    assert "planning_traj = planning_traj[:6]" in agent
    assert "planning_traj = np.zeros((6,2))" in agent
    assert "planning trajectory should be:" in ds_utils
    assert "ast.literal_eval" in ds_utils
    assert "please predict the 8s future trajectory" in ds_utils
    assert "8-second driving trajectory at 2 Hz with 16 waypoints" in constants
    assert "control.steer = np.clip(float(steer_traj), -1, 1)" in agent
    assert "control.throttle = np.clip(float(throttle_traj), 0, 0.75)" in agent
    assert "control.brake = np.clip(float(brake_traj), 0, 1)" in agent
    assert "np.clip(steer, -1.0, 1.0)" in pid
    assert "max_throttle=0.75" in pid
    assert d["output_contract"]["s7_direct_dropin"] is False

    # Two-stage training scripts.
    assert 'train_stage="first_align"' in train1 and "nsp_enable=False" in train1
    assert "epoch=1" in train1 and "include localhost:0,1,2,3" in train1
    assert 'train_stage="second_finetune"' in train2 and "nsp_enable=True" in train2
    assert "reasoning_enable=True" in train2 and "epoch=3" in train2
    assert "--deepspeed ./scripts/zero3.json" in train1 and "--deepspeed ./scripts/zero3.json" in train2
    assert "batch_size=2" in train1 and "model_max_length 32768" in train1
    assert "8 NVIDIA L20" in source or "8×L20" in source
    assert "203,353" in source and "11,047" in source
    assert "batch 16" in source

    c = d["compatibility"]
    assert c["s7_direct_dropin"] is False and c["carla_b2d_closed_loop"].startswith("reported B2D")
    assert any("no LICENSE file" in x for x in c["blockers"])
    assert any("no official ReasonPlan checkpoint" in x for x in c["blockers"])
    assert any("paper 6 surround-view vs online" in x for x in c["blockers"])
    assert "no work-zone/S5 eval" in c["s5_relation"]
    assert "No weights/dataset downloaded" in d["notes"][-1]
    assert "no LICENSE file" in source
    assert "no ReasonPlan trained checkpoint link" in source
    assert "64.01" in source and "78.02" in source

    print("OK: ReasonPlan paper/code/license/contract check (CPU only).")
    print("  CoRL 2025; arXiv 2505.20024v2; repo no LICENSE, no released ReasonPlan checkpoint")
    print("  SigLIP-SO400M + Qwen-0.5B; NSP+DeCoT; PDR 203,353/11,047")
    print("  B2D DS 64.01 / SR 34.55%; DOS zero-shot avg DS 78.02")
    print("  paper 6x1600x900 AnyRes vs online DatasetUtils only CAM_FRONT")
    print("  sensors 6V+B2D 70/110+BEv; hardcoded B2D lidar2img; text decode -> traj[:6] -> PID")
    print("  transformers qwen2 patch required; no weights/dataset/GPU/CARLA")


if __name__ == "__main__":
    main()
