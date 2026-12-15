#!/usr/bin/env python3
"""CPU-only DriveDreamer-Policy paper/code/license/contract check.

Reads local snapshot of youngzhou1999/DriveDreamer-Policy commit f35fe783.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivedreamer_policy")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    nav_license = (REPO / "third_party_licenses/navsim_LICENSE").read_text()
    depth_license = (REPO / "third_party_licenses/depth_anything_3_LICENSE").read_text()
    infer = (REPO / "infer.py").read_text()
    qwen_oft = (REPO / "starVLA/model/framework/QwenOFT.py").read_text()
    action_head = (REPO / "starVLA/model/modules/action_model/LayerwiseFM_ActionHeader.py").read_text()
    wan_head = (REPO / "starVLA/model/modules/video_model/wan_i2v_header.py").read_text()
    qwen3 = (REPO / "starVLA/model/modules/vlm/QWen3.py").read_text()
    add_tokens = (REPO / "starVLA/model/modules/vlm/tools/add_special_tokens_to_qwen.py").read_text()
    dataset = (REPO / "starVLA/dataloader/navsim_dataset.py").read_text()
    make_data = (REPO / "navsim_data_process/make_data.py").read_text()
    reqs = (REPO / "requirements_vla.txt").read_text()
    sh4 = (REPO / "scripts/4-infer.sh").read_text()
    sh5 = (REPO / "scripts/5-eval_v1.sh").read_text()
    sh6 = (REPO / "scripts/6-eval_v2.sh").read_text()
    sh8 = (REPO / "scripts/8-train.sh").read_text()
    sh7 = (REPO / "scripts/7-add_token.sh").read_text()
    cfg1225 = yaml.safe_load((REPO / "configs/cfg_yaw_1225.yaml").read_text())
    cfg1226 = yaml.safe_load((REPO / "configs/cfg_yaw_1226.yaml").read_text())

    # Paper metadata / license conflict.
    assert d["model"] == "DriveDreamer-Policy"
    assert d["arxiv"] == "2604.01765" and "v1 (2026-04-02" in d["version"]
    assert "NeurIPS 2026" in d["venue"] and "accepted" in d["venue"]
    assert len(d["authors"]) == 11 and d["authors"][0] == "Yang Zhou"
    assert any("GigaAI" in a for a in d["affiliations"]) and any("Toronto" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "CC BY-NC-ND 4.0"
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert "CC BY-NC-ND 4.0" in d["license"]["conflict"]
    assert license_text.lstrip().startswith("Apache License")
    assert nav_license.lstrip().startswith("Apache License")
    assert depth_license.lstrip().startswith("Apache License")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["paper_license"] == "CC BY-NC-ND 4.0"
    assert "NeurIPS 2026" in abstract and "89.2" in abstract and "88.7" in abstract

    # Repo metadata / release scope.
    assert audit["repo"] == "youngzhou1999/DriveDreamer-Policy"
    assert audit["commit"].startswith("f35fe7836625")
    assert audit["repo_size_kb"] == 83327 and audit["stargazers"] == 63
    assert audit["tree_file_count"] == 1448
    assert d["code"]["available"] is True
    assert audit["release_scope"]["weights_in_git"] is False
    assert "accepted to NeurIPS 2026" in readme
    assert "Code and model weights released" in readme
    assert "yangzhou99/DriveDreamer-Policy" in readme
    assert "Python 3.10" in readme and "PyTorch 2.5.1" in readme and "CUDA 12.4" in readme
    assert "Wan2.1-Fun-V1.1-1.3B-InP" in readme
    assert "Pixel-Perfect Depth" in readme
    assert "wang2.1" not in readme.lower()
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "timed out" in d["weights"]["reason"].lower()

    # Method/config contract.
    m = d["method"]
    assert m["llm"] == "Qwen3-VL-2B"
    assert "64" in m["depth_generator"] and "Depth Anything 3" in m["depth_generator"]
    assert "Wan2.1-Fun-V1.1-1.3B-InP" in m["video_generator"]
    assert "Wan-2.1-T2V-1.3B" in m["video_generator"]
    assert "3 front-facing cameras" in m["inputs"] and "cam_f0" in m["inputs"] and "no LiDAR" in m["inputs"]
    assert "100k" in m["training"] and "8x NVIDIA H20" in m["training"]
    assert cfg1225["ver_1225"] == 1
    assert cfg1225["framework"]["action_model"]["action_dim"] == 4
    assert cfg1225["framework"]["action_model"]["state_dim"] == 4
    assert cfg1225["framework"]["action_model"]["action_horizon"] == 8
    assert cfg1225["framework"]["action_model"]["num_inference_timesteps"] == 10
    assert cfg1225["framework"]["qwenvl"]["attn_implementation"] == "flash_attention_2"
    assert cfg1225["w_depth"] == 0 and cfg1225["datasets"]["video_data"]["load_2d_data"] == 0
    assert cfg1226["ver_1225"] == 2
    assert cfg1226["framework"]["action_model"]["action_dim"] == 3
    assert cfg1226["framework"]["action_model"]["state_dim"] == 3
    assert cfg1226["framework"]["action_model"]["mlp_head"] == 1
    assert cfg1226.get("w_depth", 0) == 0
    assert cfg1226["framework"]["video_model"]["config_path"].endswith("wan_civitai.yaml")
    assert "w_depth" not in cfg1226

    # Scripts / training overrides.
    assert "ver_1225: 1" in (REPO / "configs/cfg_yaw_1225.yaml").read_text()
    assert "ver_1225: 2" in (REPO / "configs/cfg_yaw_1226.yaml").read_text()
    assert "cfg_yaw_1225.yaml" in sh8
    assert "--w_depth 1" in sh8 and "--datasets.video_data.load_2d_data 1" in sh8
    assert "act_fm_size=1536" in sh8 and "act_fm_layer=24" in sh8 and "fm_repeat=8" in sh8
    assert "--trainer.max_train_steps 100000" in sh8
    assert "Wan2.1-Fun-V1.1-1.3B-InP" in sh8
    assert "num_processes=8" in sh8 and "bz=4" in sh8
    assert "flash_attention_2" in qwen3
    assert 'attn_implementation="flash_attention_2"' in add_tokens
    assert 'device_map="cuda"' in add_tokens
    assert "flash_attn==2.7.4.post1" in reqs
    assert "torch==2.5.1" in reqs and "transformers==4.57.0" in reqs
    assert "cuda" in qwen_oft and ".cuda()" in qwen_oft
    assert 'torch.autocast("cuda"' in qwen_oft
    assert "LayerwiseFlowmatchingActionHead" in action_head
    assert "def predict_action" in action_head and "num_inference_timesteps" in action_head
    assert "class WanWorldHead" in wan_head and "AutoencoderKLWan.from_pretrained" in wan_head
    assert "self.w_depth = OmegaConf.select(self.config, \"w_depth\", default=0)" in qwen_oft
    assert "self.gs_model = PixelPerfectDepth" in qwen_oft
    assert "depth_model_ckpts/ppd.pth" in (REPO / "configs/ppd_train_finetune.yaml").read_text()
    assert "depth_model_ckpts/depth_anything_v2_vitl.pth" in (REPO / "configs/ppd_train_finetune.yaml").read_text()
    assert "if not infer_not_load_wan:" in qwen_oft and "self.rgb_model = WanWorldHead" in qwen_oft
    assert "agent = VLAAgent(ckpt_dir" in infer
    assert "data_cfg.w_depth = 0" in infer
    assert infer.index("agent = VLAAgent") < infer.index("data_cfg.w_depth = 0")
    assert 'OmegaConf.update(self.model_config, "datasets.reward_data"' in infer
    assert 'OmegaConf.update(self.model_config, "datasets.vla_data"' in infer
    assert 'model_config, "w_depth"' not in infer
    assert "infer_not_load_wan=1" in infer
    assert "load_state_dict(state, strict=False)" in infer
    assert "torch.load(self.model_path, map_location=\"cpu\", weights_only=True)" in infer
    assert "deal_action_1225" in infer and "deal_action_1226" in infer and "deal_action(action" in infer
    assert "_X_MEAN, _X_STD = 10.172484, 8.805105" in infer
    assert "_Y_MEAN, _Y_STD = 0.360762, 2.277741" in infer
    assert "ver_1225 == 1" in infer and "ver_1225 == 2" in infer

    # Dataset / input preprocessing.
    assert "views = ['cam_f0', 'cam_l0', 'cam_r0']" in dataset
    assert "image_paths'][3]" in dataset
    assert "target_height=576, target_width=1024" in dataset
    assert "Image.LANCZOS" in dataset
    assert "glo_pose[:12]" in dataset
    assert "views = ['cam_f0', 'cam_l0', 'cam_r0'" in make_data
    assert "image_paths'][3:12]" in make_data
    assert "8" in str(d["method"]["action_generator"]) and "0.5" in d["method"]["action_generator"]
    assert sh4 and "infer.py" in sh4 and "--split" in sh4
    assert "navsim_v1.1" in sh5 and "run_human_agent_pdm_score_evaluation.sh" in sh5
    assert "NAVSIM_DEVKIT_ROOT" in sh6 and "run_human_agent_pdm_score_evaluation.sh" in sh6
    assert "TOKEN_LIST" in sh7 and "world_tokens_all_64.txt" in sh7
    assert "NAVSIM v2" in source and "NAVSIM v1.1" in source
    assert "two NAVSIM environments" in source.lower() or "separate conda envs" in source.lower()

    # Code audit facts present in FACTS match code.
    f = d["code_audit_findings"]
    assert "does NOT override w_depth" in f["action_only_depth_load"]
    assert "depth_model_ckpts/ppd.pth" in f["action_only_depth_load"]
    assert "infer_not_load_wan=1" in f["action_only_depth_load"]
    assert "cuda" in f["cuda_hardcoded"].lower()
    assert "flash_attn==2.7.4.post1" in f["flash_attn_pinned"]
    assert "strict=False" in f["strict_false_checkpoint"]
    assert "ver_1225=1" in f["dual_action_formats"] and "ver_1225=2" in f["dual_action_formats"]
    assert "1536" in f["script_overrides_config"] and "24" in f["script_overrides_config"]
    assert "Wan2.1-Fun-V1.1-1.3B-InP" in f["backbone_naming_mismatch"]
    assert "timeout" in f["weight_verification"].lower()

    # Results.
    r = d["results"]["paper_reported"]
    assert r["navsim_v1_pdms"] == 89.2
    assert r["navsim_v1_submetrics"] == {"NC": 98.4, "DAC": 97.1, "TTC": 95.1, "Comfort": 100.0, "EP": 83.5}
    assert r["navsim_v2_epdms"] == 88.7
    assert r["navsim_v2_submetrics"] == {"NC": 98.4, "DAC": 97.1, "DDC": 99.5, "TLC": 99.9, "EP": 87.9, "TTC": 97.7, "LK": 97.6, "HC": 98.3, "EC": 79.4}
    assert r["video"] == {"LPIPS": 0.20, "PSNR": 21.05, "FVD": 53.59}
    assert r["depth"] == {"AbsRel": 8.1, "delta1": 92.8, "delta2": 98.6, "delta3": 99.5}
    assert r["world_learning_ablation_pdms"] == {"none": 88.0, "depth_only": 88.5, "video_only": 88.9, "depth_and_video": 89.2}
    assert r["query_budget_ablation"]["32_depth_32_video_4_action"]["PDMS"] == 88.9
    assert r["query_budget_ablation"]["64_depth_64_video_8_action"]["PDMS"] == 89.2
    assert r["latency_vram_reported"] is None

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("3 front-facing cameras" in x for x in comp["blockers"])
    assert any("flash_attn 2.7.4.post1" in x for x in comp["blockers"])
    assert any("w_depth=1" in x for x in comp["blockers"])
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "not S7 deployable" in comp["s7_role"]
    assert "CPU-only" in d["notes"][-1]
    assert "license conflict" in source.lower() or "CC BY-NC-ND 4.0 vs repo Apache-2.0" in source

    print("OK: DriveDreamer-Policy paper/code/license/contract check (CPU only).")
    print("  arXiv 2604.01765v1, NeurIPS 2026 accepted; repo Apache-2.0 commit f35fe783; paper CC BY-NC-ND 4.0 conflict")
    print("  Qwen3-VL-2B + PPD depth + Wan2.1 video + flow DiT; 3 front cams 576x1024; 8xH20 100k steps")
    print("  NAVSIM v1 89.2 PDMS, v2 88.7 EPDMS, FVD 53.59, depth AbsRel 8.1; HF weights unverified")
    print("  action-only infer may still load PPD depth (w_depth=1), CUDA hardcoded, flash-attn 2.7.4.post1; no 6V/CARLA")


if __name__ == "__main__":
    main()
