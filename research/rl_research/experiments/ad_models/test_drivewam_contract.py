#!/usr/bin/env python3
"""CPU-only DriveWAM paper/code/license/contract check.

Reads local snapshot of chenshi3/DriveWAM commit 3adfdf1e.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivewam")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE.txt").read_text()
    env_text = (REPO / "environment.yml").read_text()
    env = yaml.safe_load(env_text)
    navsim_cfg = (REPO / "src/configs/navsim_cfg.py").read_text()
    physical_cfg = (REPO / "src/configs/physicalai_cfg.py").read_text()
    navsim_dataset = (REPO / "src/dataset/navsim_dataset.py").read_text()
    physical_dataset = (REPO / "src/dataset/physicalai_dataset.py").read_text()
    navsim_eval = (REPO / "src/navsim/eval.py").read_text()
    physical_eval = (REPO / "src/physicalai/eval.py").read_text()
    selective_eval = (REPO / "src/physicalai/eval_selective_kv.py").read_text()
    navsim_model = (REPO / "src/modules/navsim_model.py").read_text()
    model = (REPO / "src/modules/model.py").read_text()
    process_data = (REPO / "src/navsim/process_data.py").read_text()

    # Paper / metadata.
    assert d["model"] == "DriveWAM"
    assert d["title"].startswith("DriveWAM: Video Generative Priors Enable Scalable")
    assert d["arxiv"] == "2605.28544" and d["version"].startswith("v1 (submitted 2026-05-27")
    assert "no venue" in d["venue"] and "NeurIPS 2026" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Chen Shi"
    assert any("Chinese University of Hong Kong" in a for a in d["affiliations"])
    assert any("Didi Chuxing" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0 (arXiv default, no CC license)"
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert "PhysicalAI-Autonomous-Vehicles" in abstract and "selective KV memory" in abstract
    assert "90.1" in source and "90.1" in str(d["metrics"]) and "90.1" in readme

    # Repo / release scope.
    assert audit["repo"] == "chenshi3/DriveWAM"
    assert audit["commit"].startswith("3adfdf1ea162")
    assert d["code"]["commit"].startswith("3adfdf1ea162")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["repo_size_kb"] == 2013 and audit["stargazers"] == 76
    assert audit["tree_file_count"] == 128
    assert audit["release_scope"]["weights_in_repo"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "chenchenshi/DriveWAM" in d["weights"]["available"]
    assert "NeurIPS 2026" in readme and "90.1" in readme
    assert "0.47" in readme and "2.47" in readme
    assert "48 × NVIDIA H20" in readme or "48 x NVIDIA H20" in readme or "48 ×" in readme
    assert "robbyant/lingbot-va-base" in readme
    assert "chenchenshi/DriveWAM" in readme

    # Config / input contract.
    assert "num_steps = 100000" in navsim_cfg
    assert "height = 256" in navsim_cfg and "width = 448" in navsim_cfg
    assert "action_dim = 30" in navsim_cfg
    assert "future_action_steps = 8" in navsim_cfg
    assert "action_chunk_count = 2" in navsim_cfg and "action_chunk_steps = 8" in navsim_cfg
    assert "history_num_frames = 4" in navsim_cfg and "attn_window = 30" in navsim_cfg
    assert "used_action_channel_ids = [0, 1, 2]" in navsim_cfg
    assert '"q01": [-0.01582209, -1.76743735, -0.18790549]' in navsim_cfg
    assert "num_steps = 50000" in physical_cfg
    assert "height = 256" in physical_cfg and "width = 448" in physical_cfg
    assert "future_action_steps = 120" in physical_cfg
    assert "action_chunk_count = 4" in physical_cfg and "action_chunk_steps = 40" in physical_cfg
    assert "attn_window = 24" in physical_cfg
    assert "lingbot-va/lingbot-va-base" in navsim_cfg and "lingbot-va/lingbot-va-base" in physical_cfg

    # Data / eval path contract.
    assert "cam_f0=True" in process_data and "lidar_pc=False" in process_data
    assert "num_future_frames: int = 10" in process_data
    assert "images = np.stack(images, axis=0)" in process_data
    assert "selected_images = images[image_indices]" in navsim_dataset
    assert "self._build_prompt(command_id)" in navsim_dataset
    assert "history_poses = history_poses[-self.history_dim :]" in navsim_dataset
    assert 'images = batch["images"][:1].to(self.device)' in navsim_eval
    assert 'first_frame_latent = self._encode_images(images[:, :1])' in navsim_eval
    assert 'action_cond = torch.zeros_like(batch["actions"][:1, :, 0:1]' in navsim_eval
    assert "num_future_latents = (images.shape[1] - 1) // 4" in navsim_eval
    assert "attn_mode=\"flashattn\"" in navsim_eval
    # NAVSIM eval uses command prompt + UMT5; no Qwen3-VL in NAVSIM eval/config.
    assert "Qwen" not in navsim_eval
    assert '"autonomous driving scene, the intended route is to the left."' in navsim_cfg

    # PhysicalAI eval: GT updates + chunk resets + metric mismatch.
    assert "predict_autoregressive" in physical_eval
    assert "Autoregressive rollout over the full clip with GT updates" in physical_eval
    assert "Register GT video frame" in physical_eval
    assert "Register GT action chunk" in physical_eval
    assert "gt_latents = self._encode_images(images)" in physical_eval
    assert "actions_to_trajectory_with_reset" in physical_eval
    assert "preventing error accumulation" in physical_eval
    assert "ADE: mean displacement error over all steps" in physical_eval
    assert "FDE: mean of per-chunk final-step displacement errors" in physical_eval
    assert "return float(l2.mean()), fde" in physical_eval
    assert "attn_mode=\"flashattn\"" in physical_eval
    assert "device = f\"cuda:{rank}\"" in physical_eval
    assert "mp.spawn" in physical_eval
    assert 'default="DriveWAM/src/physicalai/eval_data/prompts_test_sample_1k.json"' in physical_eval
    assert 'default="DriveWAM/src/physicalai/eval_data/test_sample_1k.csv"' in physical_eval
    assert "eval_selective_kv.py" in readme and "SelectiveKV" in readme
    assert "attn_mode=\"flashattn\"" in selective_eval

    # Prompt JSON: 1000 test clips, chunks 0..3.
    prompts = json.loads((REPO / "src/physicalai/eval_data/prompts_test_sample_1k.json").read_text())
    assert len(prompts) == 1000
    first = next(iter(prompts.values()))
    assert {"0", "1", "2", "3"}.issubset(set(first.keys()))
    assert "prompts_dir" in physical_dataset and "prompts_store" in physical_dataset
    assert 'prompts = [""]' in physical_dataset

    # README / CLI / dependency mismatches.
    assert "--checkpoint-path" in readme
    assert '"--checkpoint"' in navsim_eval and '"--checkpoint-path"' not in navsim_eval
    assert '"--checkpoint"' in physical_eval and '"--checkpoint-path"' not in physical_eval
    assert "requirements-navsim.txt" in readme
    assert not list(REPO.rglob("requirements-navsim.txt"))
    assert any("flash-attn==2.8.3" in str(x) for x in env.values() if isinstance(x, list)) or "--no-build-isolation" in readme
    # environment.yml comments say flash-attn optional, but model import is unconditional fallback.
    assert "Install Flash Attention (optional" in env_text
    assert "from flash_attn import flash_attn_func" in model
    assert "from flash_attn_interface import flash_attn_func" in model
    assert "torch==2.9.0" in readme and "flash-attn==2.8.3" in readme

    # Checkpoint loading / base-weight dependency.
    assert "output_loading_info" in navsim_model
    assert "_init_missing_navsim_parameters" in navsim_model
    assert "model._missing_keys = missing_keys" in navsim_model
    assert "print" not in navsim_model.split("def from_pretrained", 1)[1].split("def _get_materialization_device", 1)[0]
    assert "os.path.join(config.wan22_pretrained_model_name_or_path, \"vae\")" in navsim_eval
    assert "load_text_encoder" in navsim_eval

    # Results.
    met = d["metrics"]
    assert met["navsim_v1_pdms"] == 90.1
    assert met["navsim_v1_submetrics"] == {"NC": 98.3, "DAC": 98.1, "TTC": 95.2, "Comfort": 100.0, "EP": 84.3}
    p = met["physicalai_curated_1000_clip_test"]
    assert (p["ADE_3s_m"], p["FDE_3s_m"], p["ADE_4s_m"], p["FDE_4s_m"]) == (0.47, 1.35, 0.83, 2.47)
    assert p["baselines"]["Alpamayo_1.5"]["ADE_4s"] == 1.44
    assert met["data_scaling_ade4_fde4"]["100k_se"] == [0.83, 2.47]
    ab = met["video_backbone_ablation_ade4_fde4"]
    assert ab["no_pretrained_init"] == [1.10, 3.26]
    assert ab["pretrained_no_video_supervision"] == [1.23, 3.79]
    kv = met["kv_memory_ablation_20s_clip"]
    assert kv["full"]["ADE_4s"] == 0.83 and kv["full"]["FDE_4s"] == 2.47
    assert kv["selective"]["ADE_4s"] == 0.89 and kv["selective"]["FDE_4s"] == 2.52
    assert kv["selective"]["mem_GB_300s"] == 0.25 and kv["full"]["mem_GB_300s"] == 3.07
    assert "no local latency/VRAM" in met["latency_vram_reported"]

    f = d["code_audit_findings"]
    assert "current frame only" in f["causal_navsim_eval"] or "encodes only" in f["causal_navsim_eval"]
    assert "teacher-forced" in f["physicalai_eval_gt_updates"]
    assert "not separate ADE@3s" in f["physicalai_eval_gt_updates"]
    assert "no Qwen3-VL" in f["navsim_no_vlm_guidance"]
    assert "requirements-navsim.txt" in f["readme_cli_mismatch"]
    assert "flash_attn" in f["flash_attn_import_time_mandatory"]
    assert "no CPU path" in f["eval_gpu_hardcoded"]
    assert "lingbot-va/lingbot-va-base" in f["checkpoint_loading"]
    assert "1000" in f["config_physicalai_eval"]
    assert "not accessed/downloaded/verified" in d["weights"]["available"] or "unverified" in d["weights"]["available"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("single front camera" in x for x in comp["blockers"])
    assert any("teacher-forced" in x for x in comp["blockers"])
    assert any("no CARLA/B2D" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "method watchlist" in source.lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveWAM paper/code/license/contract check (CPU only).")
    print("  arXiv 2605.28544v1 (paper nonexclusive; README claims NeurIPS 2026); repo Apache-2.0 commit 3adfdf1e")
    print("  5B Wan2.2-TI2V/LingBot-VA + 8B Qwen3-VL guidance + selective KV; single front 256x448; NAVSIM PDMS 90.1")
    print("  PhysicalAI 1k: ADE/FDE 0.47/1.35@3s, 0.83/2.47@4s; Table 2 equals full-cache, SelectiveKV 0.89/2.52")
    print("  NAVSIM eval causal (current frame/zeros cond); PhysicalAI eval GT updates + chunk resets; README CLI/missing req/flash-attn import bug; weights unverified")


if __name__ == "__main__":
    main()
