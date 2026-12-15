#!/usr/bin/env python3
"""CPU-only DriveWorld-VLA paper/code/license/contract check.

Reads local snapshot of liulin815/DriveWorld-VLA commit 830b5c04.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/driveworld_vla")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "readme.md").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    env = (REPO / "environment.yml").read_text()
    features = (REPO / "navsim/agents/ImagineWorld/ImagineWorld_features.py").read_text()
    agent = (REPO / "navsim/agents/ImagineWorld/ImagineWorld_agent.py").read_text()
    model = (REPO / "navsim/agents/ImagineWorld/ImagineWorld_model.py").read_text()
    latent = (REPO / "navsim/agents/ImagineWorld/ImagineWorld_latent_dit.py").read_text()
    reward_seg = (REPO / "navsim/agents/ImagineWorld/ImagineWorld_reward_function_seg.py").read_text()
    reward_base = (REPO / "navsim/agents/ImagineWorld/ImagineWorld_reward_function.py").read_text()
    backbone = (REPO / "navsim/agents/ImagineWorld/ImagineWorld_backbone.py").read_text()
    dataloader = (REPO / "navsim/common/dataloader.py").read_text()
    dataclasses_py = (REPO / "navsim/common/dataclasses.py").read_text()
    eval_py = (REPO / "navsim/planning/script/run_pdm_score_gpu.py").read_text()
    test_cfg = (REPO / "navsim/agents/ImagineWorld/configs/default_test.py").read_text()
    stage1_cfg = (REPO / "navsim/agents/ImagineWorld/configs/default_stage1.py").read_text()
    stage2_cfg = (REPO / "navsim/agents/ImagineWorld/configs/default_stage2.py").read_text()
    stage3_cfg = (REPO / "navsim/agents/ImagineWorld/configs/default_stage3.py").read_text()
    train_sh = (REPO / "scripts/training/run_ImagineWorld.sh").read_text()
    stage3_sh = (REPO / "scripts/training/run_ImagineWorld_stage3.sh").read_text()
    eval_sh = (REPO / "scripts/evaluation/eval_driveworld_vla.sh").read_text()

    # Paper metadata / license.
    assert d["model"] == "DriveWorld-VLA"
    assert d["arxiv"] == "2602.06521" and "v1 (2026-02-06" in d["version"]
    assert "ICML 2026" in d["venue"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Feiyang Jia"
    assert any("Beijing Jiaotong" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "no root LICENSE" in d["license"]["repo"]
    assert not (REPO / "LICENSE").exists()
    assert (REPO / "navsim/agents/ImagineWorld/models/guided_diffusion/LICENSE_MIT").exists()
    assert "91.3" in abstract and "86.8" in abstract and "0.16" in abstract

    # Repo metadata / release scope.
    assert audit["repo"] == "liulin815/DriveWorld-VLA"
    assert audit["commit"].startswith("830b5c048f16")
    assert audit["repo_size_kb"] == 3221 and audit["stargazers"] == 129
    assert audit["tree_file_count"] == 442
    assert audit["github_license"] is None
    assert audit["code_available"] is True
    assert audit["release_scope"]["navsim"] is not False
    assert audit["release_scope"]["nuscenes"].startswith("NOT released")
    assert audit["release_scope"]["weights_in_repo"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "Baidu Pan" in d["weights"]["available"]
    assert "pan.baidu.com/s/1DuGLsuK6pAfT7loUb8pm3g" in readme
    assert "[ ] Release NuScenes" in readme
    assert "[X] Release NavSim" in readme
    assert "2506.08052" in readme  # stale arXiv id in README
    assert "830b5c04" in source

    # Method / paper facts.
    m = d["method"]
    assert "Lseg + Lact" in m["stages"]["stage1_vla_wm_joint"]
    assert "LFM" in m["stages"]["stage2_action_conditioned"]
    assert "N=25" in m["stages"]["stage3_future_guided_refine"]
    assert "3×C" in m["paper_sensor_claim"] and "256x1024" in m["paper_sensor_claim"]
    assert "build_tfu_sensors" in m["code_sensor_contract"]
    assert "slice_indices=[3,11]" in m["code_sensor_contract"]
    assert "256x256 LiDAR histograms" in m["code_sensor_contract"]
    assert "120h" in m["paper_training"] and "93h" in m["paper_training"]
    assert "8xH20" in m["paper_training"]
    assert "8 future waypoints" in m["trajectory"]

    # Results/README discrepancies.
    r = d["metrics"]["paper_reported"]
    assert r["navsim_v1_pdms"] == 91.3
    assert r["navsim_v1_submetrics_paper"] == {"NC": 99.1, "DAC": 98.2, "TTC": 96.1, "Comfort": 100.0, "EP": 85.9}
    assert r["navsim_v1_submetrics_readme"]["EP"] == 81.9
    assert r["navsim_v2_epdms"] == 86.8
    assert r["navsim_v2_submetrics"] == {"NC": 98.6, "DAC": 99.1, "DDC": 99.6, "TLC": 99.8, "EP": 87.4, "TTC": 97.9, "LK": 97.0, "HC": 97.8, "EC": 78.6}
    assert r["nuscenes"]["l2_avg"] == 0.61 and r["nuscenes"]["cr_avg_pct"] == 0.16
    ab = r["ablations_navsim_v1_pdms"]
    assert ab["no_stage"] == 87.1 and ab["stage1_2_3"] == 91.3
    assert ab["non_progressive"] == 83.6 and ab["task_plus_feature_supervision"] == 91.3
    assert r["training_time_readme"]["hours"] == 24
    assert "120h" in r["training_time_readme"]["note"]
    assert r["latency_vram_paper"] is None

    # Code-level findings.
    assert "def get_agent_input_from_token(self, token: str, use_fut_frames=True)" in dataloader
    assert "agent_input.cameras[3]" in features and "agent_input.cameras[11]" in features
    assert "agent_input.lidars[3]" in features and "agent_input.lidars[11]" in features
    assert "cameras[3].cam_f0.image_path" in features
    assert "future_camera_feature" in features and "future_lidar_feature" in features
    assert "future_flatten_bev_feature_1" in model
    assert '"flatten_bev_feature_1": future_flatten_bev_feature_1' in model
    assert "results['flatten_bev_feature_1']" in latent
    assert "flatten_bev_feature = results['flatten_bev_feature_1']" in latent
    assert "result['flatten_bev_feature_1'].detach()" in reward_seg
    assert "cross_fut_bev" in reward_seg and "cross_cur_bev" in reward_seg
    assert "/e2e-data/evad-tech-vla/liulin/WoTE/pkl_dir/" in reward_seg
    assert "top.pkl" in reward_seg and "best.pkl" in reward_seg
    assert "os.makedirs" not in reward_seg
    assert "self.metric_cache_loader" in reward_base
    assert "gt_rewards, gt_scores = self.reward_fn" in reward_base
    assert "slice_indices=[3,11]" in agent
    assert "SensorConfig.build_tfu_sensors(self.slice_indices)" in agent
    assert "cam_f0=include" in dataclasses_py and "cam_l0=include" in dataclasses_py
    assert "cam_r0=include" in dataclasses_py and "lidar_pc=include" in dataclasses_py
    assert "TransfuserBackboneLatent" in model
    assert "resnet34" in stage1_cfg
    assert "class ImagineWorldConfig" in stage1_cfg
    assert "class ImagineWorldConfigStage4" in stage2_cfg
    assert "train_stage = 'stage2'" in stage2_cfg
    assert "class ImagineWorldConfigStage3" in stage3_cfg
    assert "class ImagineWorldConfigTest" in test_cfg
    assert "train_stage = 'stage5'" in test_cfg
    assert "checkpoint_path = '/e2e-data/evad-tech-vla/liulin/WoTE/ckpt/best.ckpt'" in test_cfg
    assert "metric_cache_path = '/e2e-data/evad-tech-vla/liulin/WoTE/exp/metric_cache'" in test_cfg
    assert "torch.device('cuda')" in backbone
    assert ".cuda()" in model
    assert "torch.autocast(device_type=\"cuda\"" in eval_py
    assert "run_pdm_score_gpu.py" in eval_sh or "eval_driveworld_vla" in eval_sh
    assert "agent_input = scene_loader.get_agent_input_from_token(token)" in eval_py
    assert "CONFIG_NAME=default " in train_sh or "CONFIG_NAME=default\n" in train_sh
    assert "navsim.agents.ImagineWorld.configs.${CONFIG_NAME}.ImagineWorldConfig" in train_sh
    assert not (REPO / "navsim/agents/ImagineWorld/configs/default.py").exists()
    assert "CONFIG_NAME=default_stage3" in stage3_sh
    assert "ImagineWorldConfigStage3" in stage3_sh
    assert "run_ImagineWorld_stage1.sh" in readme and not (REPO / "scripts/training/run_ImagineWorld_stage1.sh").exists()
    assert "run_ImagineWorld_stage2.sh" in readme and not (REPO / "scripts/training/run_ImagineWorld_stage2.sh").exists()
    assert "navsim/agents/WoTE/configs/default_stage1.py" in readme
    assert "torch==2.0.1" in reqs and "numpy==1.23.4" in reqs
    assert "python=3.8" in env
    assert "strict=False" in agent
    assert "/e2e-data/evad-tech-vla/liulin" in stage1_cfg

    f = d["code_audit_findings"]
    assert "use_fut_frames=True" in f["future_observation_leak"]
    assert "flatten_bev_feature_1" in f["future_observation_leak"]
    assert "lidar_pc" in f["lidar_used_despite_3xC_label"]
    assert "BEVFormer" in f["backbone_paper_mismatch"]
    assert "run_ImagineWorld_stage1.sh" in f["stale_readme_scripts"]
    assert "pkl_dir" in f["hardcoded_internal_paths"]
    assert "no LICENSE" in f["license_missing"] or "no LICENSE" in f["license_missing"].lower()
    assert "Baidu Pan" in f["weights_unverified"]
    assert "cuda" in f["cpu_cuda_hardcoding"].lower()
    assert "strict=False" in f["strict_load"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_closed_loop_code"] is False and comp["work_zone"] is False
    assert any("future frame 11" in x for x in comp["blockers"])
    assert any("no public root LICENSE" in x for x in comp["blockers"])
    assert "future-frame leak" in comp["s7_role"]
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "Future-observation leak" in source
    assert "no local checkpoint/data/GPU run" in d["metrics"]["note"]
    assert "CPU-only" in d["notes"][-1]

    print("OK: DriveWorld-VLA paper/code/license/contract check (CPU only).")
    print("  arXiv 2602.06521v1 ICML 2026 CC BY 4.0; repo commit 830b5c04 no root LICENSE/NavSim-only/Baidu Pan ckpt")
    print("  paper NAVSIM v1 91.3 PDMS / v2 86.8 EPDMS; nuScenes L2 0.61/col 0.16%; README EP 81.9 vs paper 85.9")
    print("  audit: eval uses future frame 11 cameras+LiDAR & future BEV (use_fut_frames=True); 3xC label omits LiDAR")
    print("  hardcoded /e2e-data paths & pkl_dir writes; stale scripts/config paths; CUDA hardcoded; not S7 causal/6V")


if __name__ == "__main__":
    main()
