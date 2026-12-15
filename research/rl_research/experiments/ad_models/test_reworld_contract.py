#!/usr/bin/env python3
"""CPU-only ReWorld paper/code/license/contract check.

Reads local snapshot of xiaomi-research/reworld commit 7dfacf35 + FACTS.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/reworld")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()
    pyproject = (REPO / "pyproject.toml").read_text()
    audit_text = (REPO / "repo_audit.json").read_text()
    setup_py = (REPO / "DriveLaW-Act/setup.py").read_text()
    agent = (REPO / "DriveLaW-Act/navsim/agents/videodrive/videodrive_agent.py").read_text()
    features = (REPO / "DriveLaW-Act/navsim/agents/videodrive/videodrive_features.py").read_text()
    pipeline = (
        REPO / "DriveLaW-Act/navsim/agents/videodrive/video_models/pipeline/pipeline_ltx_condition.py"
    ).read_text()
    cm = (REPO / "DriveLaW-Act/navsim/agents/videodrive/cross_modal_align.py").read_text()
    transformer = (
        REPO
        / "DriveLaW-Act/navsim/agents/videodrive/video_models/ltx_models/transformer_ltx_ig_anchor.py"
    ).read_text()
    bd_loss = (REPO / "DriveLaW-Act/navsim/agents/videodrive/beyonddrive_loss.py").read_text()
    bd_neg = (REPO / "DriveLaW-Act/navsim/agents/videodrive/beyonddrive_negatives.py").read_text()
    trainer = (REPO / "src/dualflow/trainer_dualflow_dit.py").read_text()

    cfg_stage1 = yaml.safe_load((REPO / "configs/dualflow/dit_train.online.example.yaml").read_text())
    cfg_sample = yaml.safe_load((REPO / "configs/dualflow/sample_reworld.yaml").read_text())
    cfg_eval = yaml.safe_load(
        (
            REPO
            / "DriveLaW-Act/navsim/agents/videodrive/configs/ltx_model/video_model_infer_navsim_eval.yaml"
        ).read_text()
    )
    cfg_s2 = yaml.safe_load(
        (
            REPO
            / "DriveLaW-Act/navsim/agents/videodrive/configs/ltx_model/video_model_train_stage2_align.yaml"
        ).read_text()
    )
    cfg_s3 = yaml.safe_load(
        (
            REPO
            / "DriveLaW-Act/navsim/agents/videodrive/configs/ltx_model/video_model_train_stage3_rde.yaml"
        ).read_text()
    )
    agent_cfg = yaml.safe_load(
        (REPO / "DriveLaW-Act/videodrive_agent.yaml").read_text()
    )

    assert d["model"] == "ReWorld" and d["arxiv"] == "2606.27504"
    assert "v2 (2026-08-24" in d["version"]
    assert "TPAMI" in d["venue"] and "not accepted" in d["venue"]
    assert any("Huazhong" in a for a in d["affiliations"])
    assert any("Xiaomi EV" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["commit"].startswith("7dfacf35")
    assert d["code"]["commit"].startswith("7dfacf35")
    assert audit["repo_size_kb"] == 14146 and audit["stargazers"] == 26

    # Setup metadata conflict inherited from NAVSIM.
    assert "License :: Free for non-commercial use" in setup_py
    assert 'license="apache-2.0"' in setup_py
    assert "Free for non-commercial use" in d["license"]["setup_classifier_conflict"]

    # Package/weights.
    assert 'name = "dualflow"' in pyproject
    assert 'requires-python = ">=3.10"' in pyproject
    assert '"torch>=2.6.0"' in pyproject and '"diffusers>=0.32.1"' in pyproject
    assert d["weights"]["released_per_readme"] is True
    assert d["weights"]["downloaded"] is False and d["weights"]["hf_metadata_verified"] is False
    assert "huggingface.co/tz2026/ReWorld" in readme
    assert "Aug. 25, 2026" in readme
    assert "weights" in readme and "project page" in readme
    assert d["weights"]["base_video_model"] == "LTX-Video-0.9.5"
    assert "DriveLaW" in readme and "BeyondDrive" in readme and "Internal Guidance" in readme
    assert "drive.google.com" in readme

    # Stage-1 config and Trainer IG path.
    assert cfg_stage1["steps"] == 60000 and cfg_stage1["batch_size"] == 1
    assert cfg_stage1["video_width"] == 1024 and cfg_stage1["video_height"] == 512
    assert cfg_stage1["total_source_frames"] == 33 and cfg_stage1["condition_source_frames"] == 9
    assert cfg_stage1["temporal_compression"] == 8 and cfg_stage1["spatial_compression"] == 32
    assert cfg_stage1["lambda_internal_guidance"] == 1.0
    assert cfg_stage1["internal_guidance_dit_block"] == 8
    assert cfg_stage1["internal_guidance_sampling_scale"] == 1.4
    assert cfg_stage1["dtype"] == "bf16"
    assert "/path/to/LTX-Video-0.9.5/transformer/diffusion_pytorch_model.safetensors" in cfg_stage1["transformer_weights"]
    assert cfg_sample["num_inference_steps"] == 30
    assert cfg_sample["video_width"] == 768 and cfg_sample["video_height"] == 384
    assert cfg_sample["internal_guidance_sampling_scale"] == 1.4
    assert "loss_ig" in trainer and "loss = loss + lam_ig * loss_ig" in trainer
    assert "intermediate_block_indices" in trainer and "ig_heads" in trainer

    # Stage 2/3 configs.
    assert cfg_s2["train_mode"] == "action_only"
    assert cfg_s2["cross_modal_align_blocks"] == [12]
    assert cfg_s2["lambda_cross_modal_align"] == 0.05
    assert cfg_s2["cross_modal_align_grad_video"] is False
    assert cfg_s2["train_steps"] == 50000 and cfg_s2["batch_size"] == 1
    assert cfg_s2["use_beyonddrive"] is False and cfg_s2["rde_loss_weight"] == 0
    assert cfg_s3["train_mode"] == "action_full"
    assert cfg_s3["cross_modal_align_blocks"] == [12]
    assert cfg_s3["lambda_cross_modal_align"] == 0
    assert cfg_s3["train_steps"] == 50000 and cfg_s3["batch_size"] == 1
    assert cfg_s3["use_beyonddrive"] is True
    assert cfg_s3["beyonddrive_submetric_index"] == -1
    assert cfg_s3["beyonddrive_submetric_threshold"] == 0.6
    assert cfg_s3["beyonddrive_use_delta_traj"] is True
    assert cfg_s3["rde_loss_weight"] == 0.04
    assert "/path/to/negative_sample_results" in cfg_s3["negative_samples_path"]

    # Code implementation of alignment / RDE.
    assert "class CrossModalProjector" in cm
    assert "def weighted_video_readout" in cm
    assert "token_cosine_align_loss" in cm
    assert "cross_modal_align_stopgrad_video" in transformer
    assert "ensure_cross_modal_projectors" in transformer
    assert "return_cross_modal_align" in transformer
    assert "rde_loss = -l1_distance[valid_mask].mean()" in bd_loss
    assert "use_delta_traj" in bd_loss and "diff_traj" in bd_loss
    assert "submetric_threshold: float = 0.6" in bd_neg
    assert "filtered = pred_trajectorys[valid_index]" in bd_neg
    assert "argmin" in bd_neg

    # Eval config, agent and pipeline contract/inconsistency.
    assert cfg_eval["view_mode"] == "front"
    assert cfg_eval["return_action"] is True and cfg_eval["return_video"] is False
    assert cfg_eval["num_inference_step"] == 5
    assert cfg_eval["fast_wam_inference"] is False and cfg_eval["fast_wam_strict"] is False
    assert "/path/to/LTX-Video-0.9.5" in cfg_eval["pretrained_model_name_or_path"]
    assert "/path/to/checkpoint/diffusion_pytorch_model.safetensors" in cfg_eval["diffusion_model"]["model_path"]
    assert cfg_eval["diffusion_model"]["config"]["action_expert"] is True
    assert cfg_eval["diffusion_model"]["config"]["num_layers"] == 28
    assert cfg_eval["diffusion_model"]["config"]["num_attention_heads"] == 32
    assert cfg_eval["diffusion_model"]["config"]["action_num_attention_heads"] == 16
    ts = agent_cfg["trajectory_sampling"]
    assert ts["time_horizon"] == 4 and ts["interval_length"] == 0.5
    assert ts["_target_"].endswith("TrajectorySampling")

    assert "def forward_train" in agent and "raise NotImplementedError" in agent
    assert "assert T_cond == 4" in agent
    assert "num_inference_steps = 10" in agent
    assert "num_frames=18" in agent
    assert "height, width = 768, 1344" in agent
    assert "height, width = 256, 3072" in agent
    assert "action_chunk = int(getattr(args, \"action_chunk\",8))" in agent
    assert "action_dim   = int(getattr(args, \"action_dim\", 3))" in agent
    assert "fast_wam_inference=bool(getattr(args, \"fast_wam_inference\", False))" in agent
    assert "66.74" in agent and "42" in agent and "3.53" in agent
    assert "1.57" in agent and "19.68" in agent and "1.67" in agent
    assert "SensorConfig.build_all_sensors(include=[0, 1, 2, 3,4,5,6,7,8,9,10,11])" in agent
    assert "prompt_frames: int = 9" in features
    assert "_resize_to_hw(images, 768, 1344)" in features
    assert "_resize_to_hw(images, 256, 3072)" in features
    assert "ego_statuses[:4]" in features
    assert "driving_command" in features and "vel" in features and "acc" in features
    assert "compute_video = i == 0 or return_video" in pipeline
    assert "store_buffer = i == 0 and not return_video" in pipeline
    assert "main_num_latent_frames = 4 if fast_wam_strict else 6" in pipeline
    assert "if fast_wam_inference:" in pipeline and "denoised_latents = latents" in pipeline

    # Metrics/ablations/probe.
    m = d["metrics"]
    nav = m["navsim_navtest"]
    assert nav == {"pdms": 90.4, "nc": 99.1, "dac": 98.2, "ttc": 97.7, "comfort": 99.8, "ep": 82.0}
    assert m["navsim_compare_drivelaw"]["pdms"] == 89.1
    assert m["video_nuscenes_val"] == {"fid": 4.4, "fvd": 61.9}
    assert m["video_compare_drivelaw"] == {"fid": 4.6, "fvd": 81.3}
    assert m["video_compare_epona"] == {"fid": 7.5, "fvd": 82.8}
    assert m["ablation_fvd"]["gamma_1.4"] == 61.9 and m["ablation_fvd"]["gamma_1.0"] == 78.9
    assert m["ablation_fvd"]["block_8"] == 61.9
    assert m["ablation_pdms"]["align_only"] == 89.5
    assert m["ablation_pdms"]["rde_only"] == 89.8
    assert m["ablation_pdms"]["full"] == 90.4
    assert m["ablation_pdms"]["lambda_rde_0.10"] == 85.5
    assert m["ucf101_frozen_linear_probe_top1_pct"]["reworld_full"] == 80.2
    assert m["ucf101_frozen_linear_probe_top1_pct"]["drive_law"] == 68.3
    assert m["unified_120k_from_scratch_fvd"]["reworld"] == 270.4
    assert m["unified_120k_from_scratch_fvd"]["vanilla_flow"] == 304.1
    assert m["normalized_per_step_video_training_cost"]["reworld"] == 1.003
    assert m["runtime_reported"] is False and m["gpu_model_reported"] is False

    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["single_front_camera"] is True
    assert c["carla_b2d_closed_loop"] is False and c["s7_direct_dropin"] is False
    assert any("single-front eval 768x1344" in x for x in c["blockers"])
    assert any("hardcoded" in x for x in c["blockers"])
    assert any("Free for non-commercial use" in x for x in c["blockers"])
    assert "no work-zone/S5 eval" in c["s5_relation"]
    assert "90.4" in abstract and "61.9" in abstract and "80.2" in abstract
    assert "FVD 61.9" in source and "PDMS 90.4" in source
    assert "TPAMI" in source and "not accepted" in source
    assert "60000 steps, batch_size 1" in audit_text
    assert '"stage2_repo": "train_steps 50000, batch_size 1' in audit_text
    assert '"stage3_repo": "train_steps 50000, batch_size 1' in audit_text
    assert "No weights downloaded" in d["notes"][-1]

    print("OK: ReWorld paper/code/license/contract check (CPU only).")
    print("  arXiv 2606.27504v2 (TPAMI submitted, not accepted); repo Apache-2.0 commit 7dfacf35; HF weights unverified")
    print("  2B Video DiT + 133M Action DiT; stage1 IG block8 gamma1.4, stage2 layer12 align, stage3 BeyondDrive RDE")
    print("  NAVSIM PDMS 90.4; FID 4.4/FVD 61.9; UCF-101 probe 80.2; single-front 768x1344, 4 cond frames, 8x3 traj")
    print("  eval code still hardcodes 10 steps/18 frames vs config 5/paper 30+5; fast_wam flags false")
    print("  repo configs 60k/50k batch1 vs paper 20k/6k/10k global batch64/128/160; setup license conflict")
    print("  not 6V/CARLA/B2D; no runtime numbers in paper; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
