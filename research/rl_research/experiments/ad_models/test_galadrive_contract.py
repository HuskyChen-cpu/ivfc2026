#!/usr/bin/env python3
"""CPU-only GaLaDrive paper/repo/license/contract check.

Reads local snapshot of arXiv 2612.22137v1 and GitHub SYangKay/GaLaDrive
commit fade8450. No CARLA/GPU/training call, no weights.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/galadrive")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    pyproject = (REPO / "pyproject.toml").read_text()
    env = (REPO / "environment.yaml").read_text()
    model_cfg = (REPO / "configs/model.yaml").read_text()
    navtest = (REPO / "configs/eval/navtest.yaml").read_text()
    navhard = (REPO / "configs/eval/navhard.yaml").read_text()
    install = (REPO / "docs/installation.md").read_text()
    p2c = (REPO / "docs/paper_to_code.md").read_text()
    training = (REPO / "docs/training.md").read_text()
    data_doc = (REPO / "docs/data.md").read_text()
    eval_doc = (REPO / "docs/evaluation.md").read_text()
    agent = (REPO / "src/galadrive/evaluation/navsim_agent.py").read_text()
    cameras = (REPO / "src/galadrive/data/cameras.py").read_text()
    pretrained = (REPO / "src/galadrive/models/perception/pretrained.py").read_text()
    contract = (REPO / "src/galadrive/models/wam_contract.py").read_text()
    tests = (REPO / "tests/test_wam_contract.py").read_text()
    ckpt_readme = (REPO / "checkpoints/README.md").read_text()
    notices = (REPO / "THIRD_PARTY_NOTICES.md").read_text()

    # Paper/repo/license metadata.
    assert d["model"] == "GaLaDrive"
    assert d["arxiv"] == "2612.22137"
    assert "v1" in d["version"] and "16 pages" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 6 and d["authors"][0] == "Sibing Yang"
    assert "The University of Tokyo" in d["affiliations"][0] and "Peking University" in d["affiliations"][3]
    assert "nonexclusive" in d["license"]["paper"]
    assert "no root LICENSE" in d["license"]["repo"]
    assert "421M" in abstract and "90.0" in abstract and "36.7" in abstract
    assert audit["repo"] == "SYangKay/GaLaDrive"
    assert audit["commit"] == "fade845082055d7b3b595e40aa06db82a3367caf"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] is None and "no root LICENSE" in audit["license_file"]
    assert audit["tree_blobs"] == 157 and audit["tree_blob_bytes"] == 75700
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "Checkpoints are coming soon" in readme and "Checkpoints are coming soon" in ckpt_readme
    assert "Anonymous review implementation" in readme
    assert "GUSD" in notices and "non-commercial research and evaluation use" in notices
    assert "LICENSE.md" in notices
    assert not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.pth")) and not list(REPO.rglob("*.ckpt"))

    # Config / model shape / environment / data contract.
    assert "num_cams: 8" in model_cfg and "num_frames: 1" in model_cfg
    assert "- 320" in model_cfg and "- 608" in model_cfg
    assert "num_queries: 800" in model_cfg and "num_gaussians: 28800" in model_cfg
    assert "num_latents: 512" in model_cfg and "latent_dim: 32" in model_cfg
    assert "world_hidden_dim: 768" in model_cfg and "action_hidden_dim: 768" in model_cfg
    assert "num_layers: 12" in model_cfg and "num_heads: 12" in model_cfg
    assert "ego_input_dim: 42" in model_cfg and "history_frames: 0" in model_cfg
    assert "driving_command_classes: 5" in model_cfg and "action_dim: 3" in model_cfg
    assert "perception: checkpoints/perception.pt" in model_cfg and "world_action: checkpoints/world_action.pt" in model_cfg
    assert "python=3.10" in env and "torch==2.8.0" in env and "mmsegmentation==1.2.2" in env
    assert 'requires-python = ">=3.10"' in pyproject and "torch>=2.8" in pyproject
    assert "MMCV 2.1.0" in install and "mmcv-lite" in install and "GLM" in install
    assert "576,025" in data_doc and "27,115" in data_doc and "85,109" in data_doc
    assert "21 physical values and 21 validity bits" in data_doc
    assert "only the current frame's eight" in data_doc or "current frame's eight-camera" in data_doc
    assert "100 epochs" in training and "108,012" in training and "eight processes" in training
    assert "0a380a9063d7162ec93d0f51e9990ebac585f720" in eval_doc
    assert "W1/A2" in p2c and "one-way" in p2c.lower()

    # Evaluation agent/camera/checkpoint contract.
    assert "CAMERAS = (\"cam_f0\", \"cam_l0\", \"cam_l1\", \"cam_l2\", \"cam_r0\", \"cam_r1\", \"cam_r2\", \"cam_b0\")" in agent
    assert "SensorConfig(**{name: [3] for name in CAMERAS}, lidar_pc=False)" in agent
    assert "TrajectorySampling(num_poses=8, interval_length=0.5)" in agent
    assert "requires_scene=False" in agent
    assert "galadrive_sample_key" in agent and "TokenAwareSceneLoader" in agent
    assert 'inputs["projection_matrices"] = inputs.pop("lidar2img")' in agent
    assert 'inputs["navigation_command"] = inputs.pop("command")' in agent
    assert "poses.shape != (8, 3)" in agent and "np.isfinite(poses)" in agent
    assert "CAMERAS = ('cam_f0', 'cam_l0', 'cam_l1', 'cam_l2', 'cam_r0', 'cam_r1', 'cam_r2', 'cam_b0')" in cameras
    assert "coordinate_frame" in cameras and "lidar_to_ego" in cameras
    assert "if 'undistort' not in recipe or 'native_hw' not in recipe" in cameras
    assert "if output_hw != (320, 608)" in cameras
    assert "MEAN = (123.675, 116.280, 103.530)" in cameras and "STD = (58.395, 57.120, 57.375)" in cameras
    assert "agent_input.cameras[-1]" in cameras
    assert "load_opus_r50_fpn" in pretrained and "weights_only=True" in pretrained
    assert "img_backbone" in pretrained and "img_neck" in pretrained
    assert "validate_wam_checkpoint" in contract and "validate_wam_config" in contract
    assert "history_frames" in contract and "joint_finetune" in contract and "world_pretrain" in contract
    assert "metadata is incomplete" in contract
    assert "history_mismatch_rejected_even_when_weight_shapes_match" in tests
    assert "metadata_is_required_not_inferred_from_state_shapes" in tests

    # Execute the pure-Python checkpoint metadata guard from snapshot.
    spec = importlib.util.spec_from_file_location("galadrive_wam_contract", REPO / "src/galadrive/models/wam_contract.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    cfg = dict(latent_dim=32, num_latents=512, world_horizon=8, world_hidden_dim=768,
               num_layers=12, num_heads=12, head_dim=64, ego_input_dim=42,
               ego_context_dim=256, ego_context_tokens=4, driving_command_classes=5,
               history_frames=0, time_embedding_scale=1000., dropout=0., action_hidden_dim=768,
               action_horizon=8, action_dim=3)
    mod.validate_wam_checkpoint({"stage": "joint_finetune", "model_config": {"wam": cfg}}, cfg)
    try:
        mod.validate_wam_checkpoint({"stage": "world_pretrain", "model_config": {"wam": cfg}}, cfg)
    except ValueError as e:
        assert "joint_finetune" in str(e)
    else:
        raise AssertionError("expected stage mismatch rejection")
    try:
        mod.validate_wam_config(dict(cfg, history_frames=1), cfg)
    except ValueError as e:
        assert "history_frames" in str(e)
    else:
        raise AssertionError("expected history_frames mismatch rejection")

    # Metrics/compatibility.
    m = d["metrics"]
    assert m["navtest_epdms"] == 90.0 and m["navhard_epdms"] == 36.7
    assert m["params"] == 421_000_000 and m["latency_ms_a100_b1"] == 140 and m["peak_memory_gb_a100_b1"] == 1.95
    assert m["future_occ_miou"]["1s"] == 12.55 and m["future_occ_miou"]["4s"] == 9.37
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False and comp["navsim_only"] is True
    assert any("no released weights" in x.lower() for x in comp["blockers"])
    assert "watchlist" in comp["s7_role"]
    assert "no work-zone" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: GaLaDrive paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.22137v1 (2026-12-14, 16 pages, arXiv nonexclusive-distrib 1.0; no venue)")
    print("  repo SYangKay/GaLaDrive fade8450; no root LICENSE; checkpoint coming soon; GUSD non-commercial notice")
    print("  8 cameras 320x608 current frame + calibration + 42-d causal ego + nav command; no LiDAR/radar; output 8x3 @0.5s")
    print("  semantic Gaussians 28,800 x 21 attrs, GaussianAE 512x32, WorldDiT/ActionDiT 12L/768/12 heads, W1/A2")
    print("  NAVSIM v2 Navtest 90.0 / Navhard 36.7 EPDMS; 421M; A100 140ms / 1.95GB; 8xB200 training")
    print("  strict WAM checkpoint metadata contract + missing weights; NAVSIM v2 only, not S7/S5; method watchlist")


if __name__ == "__main__":
    main()
