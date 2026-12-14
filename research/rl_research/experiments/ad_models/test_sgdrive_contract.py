#!/usr/bin/env python3
"""CPU-only SGDrive paper/code/checkpoint/contract check.

Reads local snapshot of LogosRoboticsGroup/SGDrive commit d25cdce + FACTS.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/sgdrive")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()
    docs = (REPO / "docs/Train_Eval.md").read_text()
    cfg = yaml.safe_load((REPO / "navsim/planning/script/config/common/agent/sgdrive_agent.yaml").read_text())
    agent = (REPO / "navsim/agents/sgdrive/sgdrive_agent.py").read_text()
    feats = (REPO / "navsim/agents/sgdrive/sgdrive_features.py").read_text()
    preprocess = (REPO / "navsim/agents/sgdrive/utils/internvl_preprocess.py").read_text()
    eval_sh = (REPO / "scripts/evaluation/run_sgdrive_agent_pdm_score_evaluation.sh").read_text()
    train_sh = (REPO / "scripts/training/run_sgdrive_train_multi_node_2b.sh").read_text()
    rl_sh = (REPO / "scripts/training/run_sgdrive_train_multi_node_2b_rl.sh").read_text()
    cache_sh = (REPO / "scripts/cache_dataset/run_caching_sgdrive_hidden_state.sh").read_text()

    assert d["model"] == "SGDrive" and d["arxiv"] == "2601.05640"
    assert "v2 (2026-01-12" in d["version"]
    assert d["venue"] == "CVPR 2026"
    assert any("Fudan" in a for a in d["affiliations"])
    assert any("Li Auto" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert d["license"]["repo"] == "MIT"
    assert license_text.startswith("MIT License")
    assert "Logos Robotics Group" in license_text
    assert audit["github_license"] == "MIT"
    assert audit["commit"].startswith("d25cdce")
    assert d["code"]["commit"].startswith("d25cdce")

    assert d["weights"]["released_per_readme"] is True
    assert d["weights"]["downloaded"] is False and d["weights"]["hf_metadata_verified"] is False
    assert "SII-Whaleice/SGDrive" in readme
    assert "Weight Download(coming soon)" in readme
    assert "(coming soon)" in docs
    assert "/path/to/sgdrive_agent_dit_checkpoint/*.ckpt" in eval_sh
    assert "VLM_PATH='/path/to/internvl_wm_model_save_dir'" in eval_sh
    assert "1–2 TB" in docs or "1-2 TB" in docs
    assert "Caching requires approximately" in docs

    arch = d["architecture"]
    assert "InternVL3-2B" in arch["backbone"] and "Qwen2.5" in arch["backbone"]
    assert "scene/agent/goal" in arch["world_queries"]
    assert "action_dim=3" in arch["planner"] and "action_horizon=8" in arch["planner"]
    assert "32 H20" in arch["training_hw"]
    assert "3.1M QA" in arch["stage1"] and "220 epochs" in arch["stage2"]

    # Config / contract.
    ts = cfg["trajectory_sampling"]
    assert ts["time_horizon"] == 4 and ts["interval_length"] == 0.5
    assert cfg["cam_type"] == "single"
    assert cfg["sampling_method"] == "ddim"
    assert cfg["grpo"] is False
    assert cfg["cache_hidden_state"] is True
    assert "make_sgdrive_config(" in agent
    assert "action_dim=3" in agent and "action_horizon=8" in agent
    assert "input_embedding_dim=1536" in agent and "input_embedding_dim=384" in agent
    assert "TrajectorySampling" in ts["_target_"]
    assert "future_trajectory.poses" in feats

    # Actual feature path: 4 history front-cam frames (cam_f0), not 4 distinct cameras.
    assert "for i in range(4):" in feats
    assert "image_inputs.append(cameras[i].cam_f0.image)" in feats
    assert "load_image(image_input, max_num=4)" in feats
    assert "to(torch.bfloat16)" in feats
    assert "ego_statuses[:4]" in feats
    assert "high_command_one_hot" in feats
    assert "torch.tensor(ego_statuses[-1].ego_velocity" in feats
    assert "torch.tensor(ego_statuses[-1].ego_acceleration" in feats
    assert "Predict 8 future trajectory points" in feats
    assert "(x:float, y:float, heading:float)" in feats
    assert "def load_image(" in preprocess and "dynamic_preprocess(" in preprocess
    assert "image_size=448" in preprocess or "input_size=448" in preprocess

    # cam_type is accepted in signature but never stored/used.
    assert agent.count("cam_type") == 1
    assert "self.cam_type" not in agent
    assert "agent.cam_type='single'" in eval_sh
    assert "agent.cam_type='single'" in train_sh and "agent.cam_type='single'" in rl_sh
    assert "agent.grpo=False" in eval_sh and "agent.grpo=False" in train_sh and "agent.grpo=True" in rl_sh
    assert "agent.cache_hidden_state=True" in eval_sh
    assert "use_cache_without_dataset=True" in eval_sh
    assert "agent.sampling_method=\"ddim\"" in eval_sh
    assert "TRAIN_TEST_SPLIT=navmini" in eval_sh
    assert "GPU_NUM_PER_NODE=${GPU_NUM_PER_NODE:-2}" in eval_sh
    assert "agent.checkpoint_path=\"$CHECKPOINT\"" in eval_sh
    assert "agent.vlm_path=\"$VLM_PATH\"" in eval_sh
    assert "agent.cache_mode=True" in cache_sh
    assert "agent.cache_hidden_state=True" in cache_sh
    ic = d["input_contract"]
    assert ic["cameras"] == 1 and ic["history_frames"] == 4
    assert ic["ego_status_dim"] == 8 and ic["lidar"] is False
    assert ic["fixed_rig_6v"] is False
    assert "never stores/uses" in ic["cam_type_arg"]
    oc = d["output_contract"]
    assert oc["output_shape"].startswith("8x3")
    assert oc["trajectory_sampling"]["time_horizon_s"] == 4.0
    assert oc["s7_direct_dropin"] is False

    m = d["metrics"]
    assert m["navsim_v1"]["vlm_qa_sft_pdms"] == 85.5
    assert m["navsim_v1"]["il_pdms"] == 87.4
    assert m["navsim_v1"]["il_nc_dac_ttc_comf_ep"] == [98.6, 95.1, 95.4, 100.0, 81.2]
    assert m["navsim_v1"]["rft_rl_pdms"] == 91.1
    assert m["navsim_v1"]["rft_rl_nc_dac_ttc_comf_ep"] == [98.6, 97.8, 96.2, 100.0, 85.8]
    v2 = m["navsim_v2"]
    assert v2["il_epdms"] == 86.2 and v2["nc"] == 98.6 and v2["dac"] == 94.3
    assert v2["ep"] == 86.0 and v2["ttc"] == 97.9 and v2["ec"] == 85.9
    assert m["navsim_v2_navhard_two_stage"]["il_epdms"] == 27.1

    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["carla_b2d_closed_loop"] is False
    assert c["s7_direct_dropin"] is False
    assert any("1-2 TB" in x for x in c["blockers"])
    assert any("cam_type arg present but ignored" in x for x in c["blockers"])
    assert "no work-zone/S5 eval" in c["s5_relation"]
    assert "camera-only" in abstract.lower() or "camera-only" in abstract
    assert "87.4" in source and "91.1" in source and "86.2" in source
    assert "no local runtime/CARLA/GPU" in source

    print("OK: SGDrive paper/code/checkpoint/contract check (CPU only).")
    print("  CVPR 2026; arXiv 2601.05640v2; repo MIT commit d25cdce; HF weights unverified")
    print("  InternVL3-2B + DiT; 4 history cam_f0 frames; 8x3 trajectory 4s@0.5s")
    print("  cam_type arg present but unused; actual input 4x front cam_f0")
    print("  NAVSIM v1 PDMS 85.5/87.4 IL/91.1 RL; v2 EPDMS 86.2; navhard 27.1")
    print("  separate VLM+DiT checkpoints; 1-2TB hidden cache; 32xH20 training")
    print("  not 6V/CARLA/B2D; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
