#!/usr/bin/env python3
"""CPU-only Latent-WAM paper/code/license/contract check.

Reads local snapshot of yukki555/Latent-WAM commit 504508a7.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/latent_wam")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    notice = (REPO / "NOTICE").read_text()
    third = (REPO / "THIRD_PARTY_LICENSES.md").read_text()
    gitmodules = (REPO / ".gitmodules").read_text()
    setup = (REPO / "setup.py").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    lw_reqs = (REPO / "requirements-latent-wam.txt").read_text()
    config = (REPO / "navsim/agents/latent_wam/config.py").read_text()
    agent = (REPO / "navsim/agents/latent_wam/agent.py").read_text()
    features = (REPO / "navsim/agents/latent_wam/features.py").read_text()
    preprocessing = (REPO / "navsim/agents/latent_wam/preprocessing.py").read_text()
    model = (REPO / "navsim/agents/latent_wam/model.py").read_text()
    checkpoint = (REPO / "navsim/agents/latent_wam/checkpoint.py").read_text()
    epdms = (REPO / "navsim/evaluate/latent_wam_epdms.py").read_text()
    eval_cli = (REPO / "scripts/evaluate_latent_wam_epdms.py").read_text()
    agent_yaml = yaml.safe_load((REPO / "navsim/planning/script/config/common/agent/latent_wam_agent.yaml").read_text())
    train_yaml = yaml.safe_load((REPO / "navsim/planning/script/config/training/all_navtrain_training.yaml").read_text())
    usage = (REPO / "docs/latent_wam/usage.md").read_text()
    training = (REPO / "docs/latent_wam/training.md").read_text()
    cache_doc = (REPO / "docs/latent_wam/cache-format.md").read_text()

    # Paper / metadata.
    assert d["model"] == "Latent-WAM"
    assert d["title"].startswith("Latent-WAM: Latent World Action Modeling")
    assert d["arxiv"] == "2603.24581" and d["version"].startswith("v2 (last revised 2026-10-18")
    assert "ACM MM 2026" in d["venue"] and "10.1145/3767308.3835210" in d["venue"]
    assert len(d["authors"]) == 16 and d["authors"][0] == "Linbo Wang"
    assert any("CASIA" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"] and "nonexclusive" in d["license"]["paper"]
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert "89.3" in abstract and "28.9" in abstract and "104M" in abstract

    # Code / repo / license caveats.
    assert audit["repo"] == "yukki555/Latent-WAM"
    assert audit["commit"] == "504508a73e92f846a099fae11bcfd97d41278d55"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] == "Apache-2.0"
    assert audit["repo_size_kb"] == 42493 and audit["stargazers"] == 15
    assert audit["tree_file_count"] == 242
    assert audit["release_scope"]["weights_in_repo"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "ModelScope" in d["weights"]["available"] and "b25a52e3" in d["weights"]["available"]
    assert "b25a52e3d96b7d92faf99e6d9a61eccabb07137ca93c10d83bc1422ef0c17bb1" in usage
    assert "HunyuanWorld-Mirror" in gitmodules and "HunyuanWorld-Mirror.git" in gitmodules
    assert "Tencent HunyuanWorld-Mirror Community License" in notice
    assert "not an OSI-approved open-source license" in third
    assert "legal question" in third and "obtain legal approval" in third
    assert "WorldMirror" in notice and "are NOT licensed under" in notice and "the repository's Apache License 2.0" in notice
    assert "Jinhsi555/Latent-WAM" in readme and "Jinhsi555/Latent-WAM" in usage
    assert audit["repo"] == "yukki555/Latent-WAM"
    assert "Python 3.10" in readme or "Python 3.10" in usage
    assert "PyTorch 2.4.1" in readme or "PyTorch 2.4.1" in usage
    assert "CUDA 12.4" in readme or "CUDA 12.4" in usage
    assert "89.3 EPDMS" in readme and "45.9 RC / 28.9 HD-Score" in readme
    assert "no HUGSIM code" in source
    assert "NAVSIM implementation and evaluation workflow" in readme
    assert "8 nodes × 8 GPUs" in readme or "8 nodes × 8 GPUs" in usage.replace("eight nodes with eight GPUs", "8 nodes × 8 GPUs")
    assert "32x A100" in d["method"]["training"]
    assert "64 GPUs" in d["method"]["training"]

    # Config / input contract.
    assert 'model_id: str = "facebook/dinov2-base"' in config
    assert "crop_height: int = 224" in config and "crop_width: int = 448" in config
    assert "feature_dim: int = 2048" in config and 'model_id: str = "tencent/HunyuanWorld-Mirror"' in config
    assert "num_modes: int = 4" in config
    assert "time_horizon: float = 4.0" in config and "interval_length: float = 0.5" in config
    assert "time_offsets_s: Tuple[float, ...] = (-1.5, 0.0, 2.0, 4.0)" in config
    assert "num_views: int = 3" in config and "scene_tokens_per_view: int = 16" in config
    assert "strict_checkpoint: bool = True" in config
    assert "world_model: float = 0.2" in config and "geometry: float = 0.1" in config
    assert 'CAMERA_NAMES = ("cam_l0", "cam_f0", "cam_r0")' in features
    assert "TRAINING_FRAME_INDICES = (0, 3, 7, 11)" in features
    assert "CURRENT_FRAME_INDEX = 3" in features
    assert "lidar_pc=False" in features
    assert "agent_input.cameras[3]" in features or "CURRENT_FRAME_INDEX" in features
    assert "def compute_features" in features and "CURRENT_FRAME_INDEX" in features
    assert "scene.get_future_trajectory" in features
    assert "DINO_RESIZE_SIZE: Tuple[int, int] = (256, 455)" in preprocessing
    assert "DINO_CROP_SIZE: Tuple[int, int] = (224, 448)" in preprocessing
    assert "mode=\"bicubic\"" in preprocessing or "mode='bicubic'" in preprocessing
    assert "DINO_IMAGE_MEAN" in preprocessing and "DINO_IMAGE_STD" in preprocessing
    assert agent_yaml["config"]["vision"]["crop_height"] == 224
    assert agent_yaml["config"]["vision"]["crop_width"] == 448
    assert agent_yaml["config"]["data"]["num_views"] == 3
    assert agent_yaml["config"]["data"]["time_offsets_s"] == [-1.5, 0.0, 2.0, 4.0]
    assert agent_yaml["config"]["runtime"]["strict_checkpoint"] is True
    assert agent_yaml["config"]["training"]["temporal_attention_mask"] == "block_causal"
    assert train_yaml["trainer"]["params"]["limit_val_batches"] == 5
    assert "also used for training" in (REPO / "navsim/planning/script/config/training/all_navtrain_training.yaml").read_text()

    # Model / causal inference / checkpoint.
    assert "AutoModel.from_pretrained(config.vision.model_id)" in model
    assert "if images.shape[1] != self.config.data.num_views or images.shape[-1] != 3" in model
    assert "predict expects images [B,V,H,W,C] and ego_status [B,8]" in model
    predict_body = model.split("def predict", 1)[1].split("def forward_train", 1)[0]
    assert "temporal_world_model" not in predict_body and "world_queries" not in predict_body
    assert "self.vision_encoder" in predict_body and "_decode_trajectories" in predict_body
    assert "poses[batch_indices, command.long()]" in model
    assert "mode_logits" in model
    assert "torch.load(path, map_location=\"cpu\", weights_only=True)" in checkpoint
    assert "LIGHTNING_MODEL_PREFIX = \"agent.model.\"" in checkpoint
    assert "mixed checkpoint namespaces" in checkpoint
    assert "load_state_dict(state_dict, strict=False)" in agent
    assert "if self.config.runtime.strict_checkpoint and (missing_keys or incompatible.unexpected_keys)" in agent
    assert "cuda" in agent and "cpu" in agent
    assert "transformers==4.45.2" in lw_reqs or "transformers==4.45.2" in lw_reqs.replace(" ", "")
    assert "safetensors==0.4.5" in lw_reqs
    assert "nuplan-devkit" in reqs and "numpy==1.23.4" in reqs
    assert "pytorch-lightning==2.2.1" in reqs

    # Eval protocol / CLI score scale.
    assert "if not torch.cuda.is_available():" in epdms
    assert "Latent WAM ePDMS evaluation requires a CUDA-compatible accelerator" in epdms
    assert "human_penalty_filter: bool = True" in epdms
    assert "PDMScorerConfig(human_penalty_filter=config.human_penalty_filter)" in epdms
    assert 'score_row["valid"] = True' in epdms
    assert 'average_row = score_df[score_columns].mean(skipna=True)' in epdms
    assert 'average_row["token"] = "average_all_frames"' in epdms
    assert "score_df = score_df[score_df[\"token\"].isin(target_tokens)].copy()" in epdms
    assert "human-penalty filter is enabled by default" in usage or "human-penalty filter is enabled by default" in readme
    assert "Multiply the CSV aggregate `score`\nby 100" in usage or "score × 100" in usage or "multiply" in usage.lower()
    assert "--no-human-penalty-filter" in eval_cli
    assert '"epdms": float(average_row["score"])' in eval_cli
    assert '"score" * 100' not in eval_cli and " * 100" not in eval_cli
    assert "NAVSIM-v2 navtest" not in epdms  # single-stage docstring says single-stage public ePDMS
    assert "single-stage" in epdms.lower()

    # Training/cache docs.
    assert "four-frame teacher forcing" in training
    assert "training-data subset, not a held-out split" in training
    assert "block_diagonal" in training and "block_causal" in training
    assert "The public agent YAML explicitly selects `block_causal`" in training
    assert "64 frames" not in cache_doc or "at most 64" in cache_doc
    assert "`images` | `[N, 3, 224, 448, 3]`" in cache_doc
    assert "`geometry` | `[N, 3, 519, 2048]`" in cache_doc
    assert "`ego_status` | `[N, 8]`" in cache_doc
    assert "455x256" in cache_doc and "448x224" in cache_doc
    assert "WorldMirror" in usage and "not required for evaluation" in readme

    # Facts / results.
    met = d["metrics"]
    assert met["navsim_v2_epdms"] == 89.3
    assert met["navsim_v2_submetrics"] == {"NC": 98.1, "DAC": 97.3, "DDC": 99.6, "TLC": 99.8, "EP": 87.7, "TTC": 97.3, "LK": 97.6, "HC": 98.1, "EC": 87.3}
    h = met["hugsim_zero_shot"]
    assert h["RC_avg"] == 45.9 and h["HD_score_avg"] == 28.9 and h["scenarios"] == 436
    assert h["RC_by_difficulty"] == {"Easy": 84.2, "Medium": 42.5, "Hard": 30.6, "Extreme": 35.5}
    assert "no HUGSIM code" in h["note"] or "no HUGSIM" in h["note"]
    ab = met["ablations_epdms"]
    assert ab["baseline_direct_patch_tokens"] == 87.9 and ab["full"] == 89.3
    assert ab["geometry_concatenation"] == 88.0 and ab["geometry_distillation"] == 89.3
    assert ab["dino_base_lora"] == 68.5 and ab["temporal_stride_0_to_8"] == 88.4
    assert "107 ms" in met["latency_vram_reported"] or "107ms" in met["latency_vram_reported"]
    f = d["code_audit_findings"]
    assert "only cam_l0/cam_f0/cam_r0 current frame" in f["inference_causal"]
    assert "No future sensor leak" in f["inference_causal"]
    assert "resize 455x256 -> center crop 448x224" in f["three_camera_224x448_no_lidar"]
    assert "requires torch.cuda.is_available()" in f["eval_protocol"]
    assert "human_penalty_filter=True" in f["eval_protocol"]
    assert "raw average_row" in f["eval_protocol"] or "raw" in f["eval_protocol"]
    assert "strict tensor-only" in f["checkpoint_loading"] or "strict_checkpoint" in f["checkpoint_loading"]
    assert "32x A100" in f["training_recipe_discrepancy"] and "64 GPUs" in f["training_recipe_discrepancy"]
    assert "legal question" in f["license_worldmirror_caveat"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("3 cameras" in x for x in comp["blockers"])
    assert any("WorldMirror license" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "method watchlist" in source.lower()
    assert "未实测" in d["notes"][-1]

    print("OK: Latent-WAM paper/code/license/contract check (CPU only).")
    print("  arXiv 2603.24581v2 (ACM MM 2026 Poster, ACM PDF CC BY 4.0 vs arXiv nonexclusive); repo Apache-2.0 commit 504508a7")
    print("  DINOv2-Base SCWE + WorldMirror geometry distillation (training cache) + training-only DLWM; 3 cams 224x448 current frame + ego status; no LiDAR")
    print("  NAVSIM v2 EPDMS 89.3; HUGSIM 436 zero-shot RC/HD 45.9/28.9 paper-only; 104M/191M; A100 107ms; no GPU/CARLA")
    print("  Eval requires CUDA, single-stage navtest, human_penalty_filter=True default, prints raw score (x100 doc); strict tensor-only ckpt; WorldMirror license/weight-derivative warning; weights unverified")


if __name__ == "__main__":
    main()
