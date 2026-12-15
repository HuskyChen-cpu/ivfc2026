#!/usr/bin/env python3
"""CPU-only Drive-JEPA paper/code/license/contract check.

Reads local snapshot of linhanwang/Drive-JEPA commit 548bb821.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivejepa")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    setup_v1 = (REPO / "navsim_v1/setup.py").read_text()
    setup_v2 = (REPO / "navsim_v2/setup.py").read_text()
    v1_cfg = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/drive_jepa_config.py").read_text()
    v1_agent = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/drive_jepa_agent.py").read_text()
    v1_features = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/drive_jepa_features.py").read_text()
    v1_bev = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/bevformer/bev_feature_build.py").read_text()
    v1_model = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/drive_jepa_model.py").read_text()
    v2_agent = (REPO / "navsim_v2/navsim/agents/drive_jepa_perception_based/drive_jepa_agent.py").read_text()
    v2_features = (REPO / "navsim_v2/navsim/agents/drive_jepa_perception_based/drive_jepa_features.py").read_text()
    v2_model = (REPO / "navsim_v2/navsim/agents/drive_jepa_perception_based/drive_jepa_model.py").read_text()
    free_agent = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_free/drive_jepa_agent.py").read_text()
    free_features = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_free/drive_jepa_features.py").read_text()
    free_model = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_free/drive_jepa_model.py").read_text()
    v1_encoder = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/bevformer/simple_image_encoder.py").read_text()
    v1_resnet_encoder = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/bevformer/resnet_image_encoder.py").read_text()
    msda = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/bevformer/multi_scale_deformable_attn_function.py").read_text()
    b2d_yaml = (REPO / "navsim_v1/navsim/planning/script/config/common/agent/b2d_agent.yaml").read_text()
    b2d_config = (REPO / "navsim_v1/navsim/agents/drive_jepa_perception_based/b2d_config.py").read_text()
    v1_agent_yaml = yaml.safe_load((REPO / "navsim_v1/navsim/planning/script/config/common/agent/drive_jepa_perception_based_resnet_agent.yaml").read_text())
    v2_agent_yaml = yaml.safe_load((REPO / "navsim_v2/navsim/planning/script/config/common/agent/drive_jepa_perception_based_resnet_agent.yaml").read_text())
    vjepa_license = (REPO / "navsim_v1/vjepa2/LICENSE").read_text()

    # Paper / metadata.
    assert d["model"] == "Drive-JEPA"
    assert d["title"].startswith("Drive-JEPA: Video JEPA Meets Multimodal Trajectory Distillation")
    assert d["arxiv"] == "2601.22032" and d["version"].startswith("v2 (last revised 2026-07-02")
    assert "no venue" in d["venue"] or "do not state venue" in d["venue"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Linhan Wang"
    assert "Virginia Tech" in d["affiliations"] and "XPENG Motors" in d["affiliations"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert "93.7 PDMS on v1 and 87.8 EPDMS on v2" in abstract
    assert "V-JEPA" in abstract and "Multimodal Trajectory Distillation" in abstract

    # Repo / release scope.
    assert audit["repo"] == "linhanwang/Drive-JEPA"
    assert audit["commit"].startswith("548bb8215e3a")
    assert d["code"]["commit"].startswith("548bb8215e3a")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["repo_size_kb"] == 7258 and audit["stargazers"] == 212
    assert audit["forks"] == 12 and audit["open_issues"] == 4
    assert audit["tree_file_count"] == 693
    assert audit["release_scope"]["weights_in_repo"] is False
    assert audit["release_scope"]["b2d_agent_checkpoint"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "LinhanWang/Drive-JEPA" in d["weights"]["available"]
    assert "93.3 PDMS on v1" in readme and "87.8 EPDMS on v2" in readme
    assert "Release code and checkpoints for navsim v1" in readme
    assert "- [ ] Release code and checkpoints for Bench2Drive" in readme
    assert "huggingface-cli download LinhanWang/Drive-JEPA" in readme
    assert "tested training on two L40S/A30/V100 GPUs" in readme
    assert "pip install torch==2.1.0" in readme
    assert "Torch==2.1.0" in readme or "torch==2.1.0" in readme
    assert "License :: Free for non-commercial use" in setup_v1 and 'license="apache-2.0"' in setup_v1
    assert "License :: Free for non-commercial use" in setup_v2
    assert "MIT License" in vjepa_license and "Meta Platforms" in vjepa_license
    assert (REPO / "navsim_v1/vjepa2/APACHE-LICENSE").is_file()
    assert (REPO / "navsim_v1/data/8192.npy").is_file()

    # Config / input contract.
    assert 'image_architecture: str = "vit_large"' in v1_cfg
    assert "return 4 if self.use_resnet else 1" in v1_cfg
    assert "4 surround cameras (1 frame)" in v1_cfg
    assert "proposal_num: int = 32" in v1_cfg and "num_pseudo_targets: int = 4" in v1_cfg
    assert "cam_f0=[3] if self._config.use_resnet else [2, 3]" in v1_agent
    assert "cam_l0=[3]" in v1_agent and "lidar_pc=[]" in v1_agent
    assert 'np.load("./data/8192.npy")' in v1_agent
    assert "self.anchors = poses[:, 4::5]" in v1_agent
    assert "cameras = agent_input.cameras" in v1_features
    assert "cameras[-1].cam_f0.image" in v1_features and "cameras[-2].cam_f0.image" in v1_features
    assert "cameras[-1]" in free_features and "cameras[-2]" in free_features
    assert "future" not in v1_features.split("class DriveJEPAFeatureBuilder", 1)[1].split("def _get_lidar_feature", 1)[0].lower()
    assert "future" not in free_features.split("class DriveJEPAFeatureBuilder", 1)[1].split("class DriveJEPAFeatureDIBuilder", 1)[0].lower()
    assert "np.linalg.inv(cam.sensor2lidar_rotation)" in v1_bev
    assert "for cam in [cameras.cam_b0, cameras.cam_f0, cameras.cam_l0,cameras.cam_r0]" in v1_bev
    assert "_get_bev_feature(agent_input, return_images=self._config.use_resnet)" in v1_features
    assert "def _get_lidar_feature" in v1_features and "#features[\"lidar_feature\"]" in v2_features
    assert "features[\"lidar_feature\"] =" not in v1_features
    assert "front_only=true" in (REPO / "navsim_v1/scripts/evaluation/eval_drive_jepa_perception_free.sh").read_text()
    assert "double_image=true" in (REPO / "navsim_v1/scripts/evaluation/eval_drive_jepa_perception_free.sh").read_text()
    assert "static front +\n        # previous frame" not in v1_features  # no such comment; actual logic is two camera entries

    # Scripts / YAML inconsistencies.
    assert v1_agent_yaml["config"]["proposal_num"] == 64
    assert v1_agent_yaml["config"]["num_pseudo_targets"] == 1
    assert v2_agent_yaml["config"]["proposal_num"] == 32
    assert v2_agent_yaml["config"]["num_pseudo_targets"] == 2
    v1_resnet_train = (REPO / "navsim_v1/scripts/training/train_drive_jepa_perception_based_resnet.sh").read_text()
    v1_vitl_train = (REPO / "navsim_v1/scripts/training/train_drive_jepa_perception_based.sh").read_text()
    assert "trainer.params.max_epochs=25" in v1_resnet_train
    assert "trainer.params.max_epochs=20" in v1_vitl_train
    assert "dataloader.params.batch_size=32" in v1_vitl_train
    v1_eval_vitl = (REPO / "navsim_v1/scripts/evaluation/eval_drive_jepa_perception_based.sh").read_text()
    assert "/home/linhan/navsim_workspace/exp/Drive-JEPA-cache" in v1_eval_vitl
    assert "export PYTHONPATH=$NAVSIM_DEVKIT_ROOT:$PYTHONPATH" in v1_eval_vitl
    v2_eval_vitl = (REPO / "navsim_v2/scripts/evaluation/eval_drive_jepa_perception_based.sh").read_text()
    assert "PYTHONPATH" not in v2_eval_vitl
    assert "run_pdm_score_sequential.py" in v2_eval_vitl
    assert "metric_cache_path=$CACHE_PATH" in v2_eval_vitl

    # Model / dependency contract.
    assert "vitl_merge_3dataset_e50.pt" in v1_encoder and "./vjepa2/configs/eval/vitl/in1k.yaml" in v1_encoder
    assert "from vjepa2.evals.image_classification_frozen.modelcustom.vit_encoder import init_module" in v1_encoder
    assert "pretrain_pt_path" in free_model and "./vjepa2/configs/eval/vitl/in1k.yaml" in free_model
    assert "timm.create_model(config.image_architecture, pretrained=True" in v1_resnet_encoder
    assert "from mmcv.utils import ext_loader" in msda and "ms_deform_attn_forward" in msda
    assert "numpy==1.24.0" in reqs
    assert "-f https://download.openmmlab.com/mmcv/dist/cu121/torch2.1/index.html" in reqs
    assert "mmcv_full==1.7.2" in reqs and "mmdet==2.28.2" in reqs
    assert "nuplan-devkit" in reqs
    assert "load_state_dict({k.replace(\"agent._pad_model\", \"_pad_model\"): v for k, v in state_dict.items()})" in v1_agent
    assert "torch.load(self._checkpoint_path)[\"state_dict\"]" in v1_agent

    # B2D unreleased / partial code.
    assert "navsim.agents.pad.pad_agent.PadAgent" in b2d_yaml
    assert "PadConfig" in b2d_yaml
    assert "b2d = True" in b2d_config and "proposal_num: int = 64" in b2d_config
    assert "Bench2Drive" in readme and "Release code and checkpoints for Bench2Drive" in readme
    assert not list(REPO.rglob("*b2d*agent.py"))

    # v2 calibration path unwired in snapshot feature builder.
    assert "calibrate_score" in v2_model
    assert "past_ego_simulated_states" in v2_model and "observation_interval" in v2_model
    assert "TODO: 1. simulate states; 2. calculate EC; 3. Calibrate pdm_score" in v2_model
    assert "past_ego_simulated_states" not in v2_features
    assert "observation_interval" not in v2_features
    assert "metric_cache" not in v2_features
    assert "return \"drive_jepa_resnet_feature\" if self._config.use_resnet else \"pad_feature\"" in v2_features

    # Results.
    met = d["metrics"]
    v1 = met["navsim_v1"]
    assert v1["perception_free_vit_l_pdms"] == 89.0
    assert v1["perception_based_resnet34_pdms"] == 91.5
    assert v1["perception_based_vit_l_pdms"] == 93.7
    assert "93.3" in v1["note"]
    v2 = met["navsim_v2"]
    assert v2["resnet34_epdms"] == 85.4 and v2["vit_l_epdms"] == 87.8
    assert v2["ablation_table6_epdms"]["full"] == 87.8
    assert v2["pseudo_teacher_ablation_epdms"] == {"0": 87.2, "1": 87.8, "2": 87.7, "4": 87.8, "8": 87.5}
    b2d = met["bench2drive_paper_table4"]
    assert b2d["SR_pct"] == 36.82 and b2d["DS"] == 64.52
    assert "unchecked" in b2d["note"] or "paper-only" in b2d["note"]
    assert met["latency_vram_reported"] is None

    f = d["code_audit_findings"]
    assert "no future" in f["causal_inputs_no_future_leak"].lower()
    assert "4 surround cameras" in f["camera_claim_vs_code"]
    assert "proposal_num=64" in f["config_inconsistencies"]
    assert "mmcv_full==1.7.2" in f["cwd_hardcodes_and_deps"]
    assert "no Drive-JEPA driving dataset curation" in f["pretraining_release_gap"]
    assert "PAD" in f["b2d_unreleased"]
    assert "Free for non-commercial use" in f["license_conflict_and_weights"]
    assert "not accessed/downloaded/verified" in d["weights"]["available"] or "not accessed/downloaded/verified" in f["license_conflict_and_weights"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("single front camera" in x for x in comp["blockers"])
    assert any("B2D paper numbers" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "method watchlist" in source.lower()
    assert "未实测" in d["notes"][-1]

    print("OK: Drive-JEPA paper/code/license/contract check (CPU only).")
    print("  arXiv 2601.22032v2 CC BY 4.0 (no venue stated); repo Apache-2.0 commit 548bb821 (setup noncommercial classifier conflict)")
    print("  V-JEPA 330h pretrain + proposal-centric planner + MTD + momentum selection; NAVSIM v1 89.0/91.5/93.7 (README 93.3); v2 87.8")
    print("  B2D paper DS 64.52/SR 36.82% but unreleased (b2d yaml points to PAD); ViT/L front 2-frame 512x256, ResNet34 4 cameras; no future leak/LiDAR")
    print("  Requires HF cache, mmcv CUDA ext, torch2.1 cu121; hf weights/caches unverified; method watchlist")


if __name__ == "__main__":
    main()
