#!/usr/bin/env python3
"""CPU-only ExploreVLA paper/code/checkpoint/contract check.

Reads local snapshot of zihaosheng/ExploreVLA commit 8b35212 + FACTS.
No model import, no weights, no GPU/CARLA/HUGSIM.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/explorevla")


def cfgval(cfg, key):
    v = cfg[key]
    return v["default"] if isinstance(v, dict) and "default" in v else v


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()
    sh = (REPO / "vla_e2e.sh").read_text()
    py = (REPO / "vla_e2e.py").read_text()
    showo = (REPO / "models/modeling_showo.py").read_text()
    head = (REPO / "models/action_head.py").read_text()
    cfg = yaml.safe_load((REPO / "configs/e2e_navsim.yaml").read_text())

    assert d["model"] == "ExploreVLA" and d["arxiv"] == "2604.02714"
    assert "v2 (2026-06-29" in d["version"] and d["venue"] == "ECCV 2026"
    assert any("Bosch" in a for a in d["affiliations"])
    assert any("Wisconsin" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert d["license"]["repo"] == "MIT"
    assert license_text.startswith("MIT License")
    assert audit["github_license"] == "MIT"
    assert "nonexclusive" in audit["paper_license"]
    assert audit["commit"].startswith("8b35212")
    assert d["code"]["commit"].startswith("8b35212")

    assert d["weights"]["released_per_readme"] is True
    assert "Stage 1 SFT" in d["weights"]["released_checkpoint"]
    assert "Additional checkpoints may be added" in d["weights"]["additional_checkpoints"]
    assert d["weights"]["downloaded"] is False and d["weights"]["hf_metadata_verified"] is False
    assert "zihaosheng/ExploreVLA" in readme
    assert "Stage 1 — SFT" in readme
    assert "Additional checkpoints may be added as the release progresses." in readme
    assert "HUGSIM" in readme and "obs_pipe" in readme and "plan_pipe" in readme

    arch = d["architecture"]
    assert "Show-o" in arch["backbone"] and "Phi-1.5" in arch["backbone"] and "MAGVIT-v2" in arch["backbone"]
    assert "RGB" in arch["world_model"] and "depth" in arch["world_model"]
    assert "GRPO" in arch["stage2"] and "delta 0.9" in arch["stage2"] and "lambda 0.5" in arch["stage2"]
    assert "PDMS" in arch["reward"] and "entropy" in arch["reward"]

    # Config snapshot checks.
    assert cfg["experiment"]["eval_only"] is True
    assert cfg["experiment"]["stage"] == "sft"
    assert cfg["experiment"]["add_ego"] is True and cfg["experiment"]["add_cmd"] is True
    assert cfg["model"]["showo"]["pretrained_model_path"] == "showlab/show-o-w-clip-vit"
    assert cfg["model"]["showo"]["llm_model_path"] == "microsoft/phi-1_5"
    assert cfg["model"]["showo"]["vocab_size"] == 58498
    assert cfg["model"]["vq_model"]["type"] == "magvitv2"
    assert cfg["model"]["vq_model"]["num_vq_embeddings"] == 8192
    assert cfg["dataset"]["preprocessing"]["resolution"] == [256, 448]
    assert cfg["dataset"]["params"]["context_length"] == 2
    assert cfg["dataset"]["ctd"]["context_length"] == 2
    assert cfg["dataset"]["ctd"]["fps"] == 10
    views = cfg["dataset"]["ctd"]["views"]
    assert views["CAM_F0"] == "/nuscenes_front"
    assert all(views[k] == "" for k in ("CAM_L0", "CAM_L1", "CAM_L2", "CAM_R0", "CAM_R1", "CAM_R2", "CAM_B0"))
    assert float(cfg["optimizer"]["params"]["learning_rate"]) == 3e-6
    assert cfg["training"]["lora_enable"] is True
    assert "q_proj" in cfg["training"]["lora_target_modules"]
    assert cfg["training"]["mixed_precision"] == "bf16"
    assert cfg["training"]["max_train_steps"] == 320000

    # Actual code checks: single front input, 8-dim ego, 8x3 trajectory, image gen, HUGSIM FIFOs.
    assert "prev_img = obs['rgb']['CAM_FRONT']" in py
    assert "(450, 800, 3)" in py
    assert "CAM_FRONT_LEFT" in py and "CAM_FRONT_RIGHT" in py
    assert "transforms.Resize((256, 448)" in py
    assert "ego_status = np.concatenate([velo, acc, command], axis=0)" in py
    assert "(8,)" in py
    assert "command[2] = 1" in py and "command[0] = 1" in py and "command[1] = 1" in py
    assert "os.mkfifo(obs_pipe)" in py and "os.mkfifo(plan_pipe)" in py
    assert "with open(obs_pipe, \"rb\") as pipe:" in py
    assert "with open(plan_pipe, \"wb\") as pipe:" in py
    assert "future_trajectories = torch.zeros((1, 8, 3)" in py
    assert "gen_image_token_ids, traj" in py
    assert "navsim_gen(" in py
    assert "vq_model.decode_code(gen_image_token_ids)" in py
    assert "way_points = traj[0, :, :2].cpu().numpy()[:, ::-1]" in py
    assert "pickle.dumps(way_points)" in py
    assert "def navsim_gen(" in showo
    assert "action_len=8" in showo
    assert "genframe_token.append" in showo
    assert "action_forward" in showo
    assert "class MlpDecoder" in head
    assert "accelerate launch" in sh
    assert "conda activate showo" in sh
    assert "--server_output" in sh
    assert "DeepSpeed" in py or "deepspeed" in py.lower()

    ic = d["input_contract"]
    assert ic["cameras"] == 1 and ic["image_shape_hw"] == [256, 448]
    assert ic["history_frames"] == 2 and ic["ego_status_dim"] == 8
    assert ic["lidar"] is False and ic["fixed_rig_6v"] is False
    assert ic["requires_hugsim"] is True
    assert "obs_pipe" in ic["hugsim_pipe_protocol"] and "plan_pipe" in ic["hugsim_pipe_protocol"]
    oc = d["output_contract"]
    assert oc["trajectory_shape"].startswith("8x3")
    assert "gen_image_token_ids" in oc["image_generation_at_inference"]
    assert oc["s7_direct_dropin"] is False

    m = d["metrics"]
    assert m["navsim_v1"]["single_pdms"] == 90.4 and m["navsim_v1"]["best_of_6_pdms"] == 93.7
    assert m["navsim_v1"]["single_nc_dac_ep_ttc_comf"] == [98.8, 98.4, 83.5, 96.5, 99.9]
    assert m["navsim_v1"]["best_of_6_nc_dac_ep_ttc_comf"] == [99.4, 98.9, 88.3, 98.3, 99.7]
    assert m["navsim_v2"]["epdms"] == 88.8
    assert m["stage1_ablation_pdms"] == {"none": 86.2, "rgb_only": 87.9, "depth_only": 87.8, "rgb_and_depth": 88.5}
    assert m["stage2_reward_ablation_pdms"] == {
        "no_reward_stage1": 88.50, "pdms_only": 90.19, "image_only": 88.53, "both": 90.36
    }
    assert m["nuscenes_stage1_open_loop"]["stp3_protocol_avg_l2_m"] == 0.44
    assert m["nuscenes_stage1_open_loop"]["stp3_protocol_avg_collision_pct"] == 0.10
    assert m["nuscenes_stage1_open_loop"]["uniad_protocol_avg_l2_m"] == 0.77
    assert m["hugsim_zero_shot_hd_score"] == {
        "KITTI-360": 0.105, "Waymo": 0.360, "nuScenes": 0.517, "PandaSet": 0.821
    }
    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["carla_b2d_closed_loop"] is False
    assert c["s7_direct_dropin"] is False
    assert any("Stage 1 SFT" in x for x in c["blockers"])
    assert any("HUGSIM is 3DGS" in x for x in c["blockers"])
    assert "no construction/work-zone evaluation" in c["s5_relation"]
    assert "93.7" in abstract and "88.8" in abstract
    assert "Stage 1 SFT only" in source and "HD-Score" in source

    print("OK: ExploreVLA paper/code/checkpoint/contract check (CPU only).")
    print("  ECCV 2026; arXiv 2604.02714v2; repo MIT commit 8b35212")
    print("  Show-o + future RGB/depth tokens; single front 256x448; 2-frame input; 8x3 traj")
    print("  PDMS 90.4 single / 93.7 best-of-6; EPDMS 88.8; Stage1 SFT 88.5")
    print("  released checkpoint: Stage1 SFT only; 93.7 needs Stage2 GRPO+best-of-6")
    print("  vla_e2e.py HUGSIM FIFO; navsim_gen still generates RGB/depth tokens + VQ decode")
    print("  not 6V/CARLA/B2D; weights unverified; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
