#!/usr/bin/env python3
"""CPU-only DriveLaW paper/code/license/contract check.

Reads local snapshot of xiaomi-research/drivelaw commit 243e0e41 + FACTS.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivelaw")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()
    act_readme = (REPO / "DriveLaW-Act/README.md").read_text()
    setup_py = (REPO / "DriveLaW-Act/setup.py").read_text()
    agent = (REPO / "DriveLaW-Act/navsim/agents/videodrive/videodrive_agent.py").read_text()
    features = (REPO / "DriveLaW-Act/navsim/agents/videodrive/videodrive_features.py").read_text()
    cfg_path = REPO / "DriveLaW-Act/navsim/agents/videodrive/configs/ltx_model/video_model_infer_navsim_eval.yaml"
    cfg = yaml.safe_load(cfg_path.read_text())
    agent_cfg = yaml.safe_load((REPO / "DriveLaW-Act/navsim/planning/script/config/common/agent/videodrive_agent.yaml").read_text())
    eval_sh = (REPO / "DriveLaW-Act/scripts/evaluation/run_videodrive_agent_pdm_score_evaluation.sh").read_text()
    train_sh = (REPO / "DriveLaW-Act/scripts/training/run_videodrive_train.sh").read_text()
    cache_sh = (REPO / "DriveLaW-Act/scripts/evaluation/run_caching_videodrive_hidden_state.sh").read_text()
    infer_readme = (REPO / "DriveLaW-Video/Infer/README.md").read_text()
    infer_sh = (REPO / "DriveLaW-Video/Infer/infer.sh").read_text()

    assert d["model"] == "DriveLaW" and d["arxiv"] == "2512.23421"
    assert "v3 (2026-04-17" in d["version"]
    assert d["venue"] == "CVPR 2026"
    assert any("Huazhong" in a for a in d["affiliations"])
    assert any("Xiaomi EV" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["commit"].startswith("243e0e41")
    assert d["code"]["commit"].startswith("243e0e41")

    # Setup metadata conflict.
    assert "License :: Free for non-commercial use" in setup_py
    assert 'license="apache-2.0"' in setup_py
    assert "Free for non-commercial use" in d["license"]["setup_classifier_conflict"]

    # Weights and base model.
    assert d["weights"]["released_per_readme"] is True
    assert d["weights"]["downloaded"] is False and d["weights"]["hf_metadata_verified"] is False
    assert "huggingface.co/tz2026/DriveLaW" in readme
    assert "Weights of DriveLaW-Video and DriveLaW-Act have been released" in readme
    assert d["weights"]["base_video_model"] == "LTX-Video-0.9.5"
    assert "DriveLaW-Act" in act_readme
    assert "1344×768" in act_readme
    assert "/path/to/DriveLaW-Video" in cfg["pretrained_model_name_or_path"]
    assert "diffusion_pytorch_model.safetensors" in cfg["diffusion_model"]["model_path"]
    assert cfg["num_inference_step"] == 5
    assert cfg["return_action"] is True and cfg["return_video"] is False
    assert cfg["view_mode"] == "front"
    assert "load_weights: true" in cfg_path.read_text()
    assert "use_deepspeed: true" in cfg_path.read_text()

    # Trajectory/agent config.
    ts = agent_cfg["trajectory_sampling"]
    assert ts["time_horizon"] == 4 and ts["interval_length"] == 0.5
    assert agent_cfg["config_file"] == "" and agent_cfg["device"] == "cuda"
    assert ts["_target_"].endswith("TrajectorySampling")

    # Agent/features contract and inconsistencies.
    assert "def forward_train" in agent and "raise NotImplementedError" in agent
    assert "assert T_cond == 4" in agent
    assert "num_inference_steps=10" in agent
    assert "num_frames=18" in agent
    assert 'num_steps  = int(getattr(args, "num_inference_step", 20))' in agent
    assert "return_action=True" in agent and "return_video=False" in agent
    assert "action_chunk = int(getattr(args, \"action_chunk\",8))" in agent
    assert "action_dim   = int(getattr(args, \"action_dim\", 3))" in agent
    assert "denorm_odo(actions)" in agent
    assert "66.74" in agent and "42" in agent and "3.53" in agent
    assert "height, width = 768, 1344" in agent
    assert "height, width = 256, 3072" in agent
    assert "def _grab_cam" in features and "cam_f0" in features
    assert "def _grab_surround" in features and '"cam_b0"' in features
    assert "prompt_frames: int = 9" in features
    assert "_resize_to_hw(images, 768, 1344)" in features
    assert "_resize_to_hw(images, 256, 3072)" in features
    assert "ego_statuses[:4]" in features
    assert "driving_command" in features and "vel" in features and "acc" in features
    assert "SensorConfig.build_all_sensors(include=[0, 1, 2, 3,4,5,6,7,8,9,10,11])" in agent

    # Scripts are placeholder paths / torchrun.
    assert "run_pdm_score_videodrive.py" in eval_sh
    assert "torchrun --nproc_per_node=$RESOURCE_GPU" in eval_sh
    assert "agent=videodrive_agent" in eval_sh
    assert "/path/to/DriveLaW-Act" in eval_sh and "/path/to/dataset" in eval_sh
    assert "run_training_videodrive.py" in train_sh and "cache_path='/path/to/DriveLaW-Act/videodrive_agent_cache_dir_final_front'" in train_sh
    assert "run_dataset_caching.py" in cache_sh and "videodrive_agent_cache_dir_final_front" in cache_sh
    assert "num_inference_steps" in infer_readme and "--num_frames" in infer_readme
    assert "--condition_frames 9" in infer_sh and "--num_inference_steps 30" in infer_sh

    # Metrics.
    m = d["metrics"]
    nav = m["navsim_v1"]
    assert nav["pdms"] == 89.1 and nav["nc"] == 99.0 and nav["dac"] == 97.1
    assert nav["ttc"] == 96.7 and nav["comfort"] == 100.0 and nav["ep"] == 81.3
    assert m["video_nuscenes_val"] == {"fid": 4.6, "fvd": 81.3}
    assert m["video_compare_epona"] == {"fid": 7.5, "fvd": 82.8}
    assert m["nuscenes_open_loop"] == {"avg_l2_m": 1.15, "avg_collision_pct": 0.24}
    assert m["nuscenes_compare_epona"] == {"avg_l2_m": 1.25, "avg_collision_pct": 0.36}
    assert m["video_pretrain_scaling_pdms"] == {"0": 85.9, "76k": 87.0, "3.8M": 87.8, "7.6M": 89.1}
    rt = m["runtime_h20_1024x512"]
    assert rt == {"params_b": 2.0, "traj_s": 0.71, "frame_s": 0.21}
    assert m["runtime_rs4090_1280x704_30steps_s_per_frame"] == 0.39

    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["single_front_camera"] is True
    assert c["carla_b2d_closed_loop"] is False and c["s7_direct_dropin"] is False
    assert any("single front 768x1344" in x for x in c["blockers"])
    assert any("hardcodes 10 video steps" in x for x in c["blockers"])
    assert any("Free for non-commercial use" in x for x in c["blockers"])
    assert "no work-zone/S5 eval" in c["s5_relation"]
    assert "FID 4.6" in source and "89.1" in source
    assert "No weights downloaded" in d["notes"][-1]
    assert "world model" in abstract.lower() or "World models" in abstract

    print("OK: DriveLaW paper/code/license/contract check (CPU only).")
    print("  CVPR 2026; arXiv 2512.23421v3; repo Apache-2.0 commit 243e0e41; HF weights unverified")
    print("  2B LTX-Video + 133M diffusion planner; single-front 768x1344; 4 cond frames; 8x3 traj")
    print("  NAVSIM PDMS 89.1; FID 4.6/FVD 81.3; nuScenes open-loop L2 1.15/0.24%")
    print("  code hardcodes 10 video steps/num_frames=18 vs config 5/paper 30+5")
    print("  setup.py 'Free for non-commercial' classifier vs Apache-2.0; forward_train NotImplemented")
    print("  not 6V/CARLA/B2D; HF weights unverified; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
